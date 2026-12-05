import importlib.util
from pathlib import Path

import numpy as np
import pytest


def load(name):
    path=Path(__file__).resolve().parents[2]/"tools/validation/salinity_matched_reference"/(name+".py")
    spec=importlib.util.spec_from_file_location("test_salinity_matched_"+name,path)
    value=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


run,score=load("run"),load("score")
primary=load("audit_primary")


def test_dss_status_units_and_missing_values_are_hard_gates():
    values,receipt=run.parse_dss("UMHOS/CM INST-VAL 2 0\n100\n200\n",2)
    np.testing.assert_array_equal(values,[100,200])
    assert receipt["status"]==0
    for text in ("UMHOS/CM INST-VAL 2 1\n100\n200", "US/CM PER-AVER 2 0\n100\n200",
                 "MG/L INST-VAL 2 0\n100\n200", "US/CM INST-VAL 2 0\n100\n-901",
                 "US/CM INST-VAL 2 0\n100", "US/CM INST-VAL 2 0\n100\nnan"):
        with pytest.raises(ValueError):
            run.parse_dss(text,2)


def test_periodic_control_wraps_without_future_target_access_and_keeps_gaps():
    origin=100*86400
    past=[(origin-(95-i)*900,float(i)) for i in range(96) if i!=4]
    future=[(origin+900,999999.)]
    times=origin+np.arange(1,193)*900
    control,receipt=run.causal_baselines(times,origin,past+future)
    assert receipt["future_rows_ignored"]==1
    assert control["persistence"][0]==95.
    assert control["previous_24h_repeat"][0]==0.
    assert control["previous_24h_repeat"][95]==95.
    assert control["previous_24h_repeat"][96]==0.
    assert np.isnan(control["previous_24h_repeat"][[4,100]]).all()
    assert control["preceding_25h_mean"][0]==pytest.approx(np.mean([i for i in range(96) if i!=4]))


def test_causal_control_age_and_coverage_thresholds():
    times=np.arange(1,97)*900
    controls,receipt=run.causal_baselines(times,0,[(-7201,500.),(900,999.)])
    assert np.isnan(controls["persistence"]).all()
    assert np.isnan(controls["preceding_25h_mean"]).all()
    assert receipt["mean_valid_slots"]==0
    controls,_=run.causal_baselines(times,0,[(0,15.),(-7200,30.)])
    assert controls["persistence"][0]==15.


def test_shared_mask_and_daily_threshold_cannot_hide_candidate_gaps():
    times=np.arange(1,1345)*900
    observed=np.full(len(times),100.)
    one=observed+10
    two=observed-5
    two[:49]=np.nan
    row,mask=score.evaluate(times,observed,{"one":one,"two":two},np.ones(len(times))*2)
    assert mask.sum()==1295
    assert row["branches"]["one"]["n"]==row["branches"]["two"]["n"]==1295
    assert row["days"][0]["common_samples"]==47
    assert not row["days"][0]["accepted"]
    assert row["daily"]["one"]["daily_mean"]["n"]==13
    assert row["daily"]["one"]["daily_mean"]["mae"]==10.


def test_hydro_comparison_rejects_changed_history_but_allows_only_path_field(tmp_path):
    h5py=pytest.importorskip("h5py")
    a,b=tmp_path/"a.h5",tmp_path/"b.h5"
    dtype=np.dtype([("name","S10"),("file","S40"),("path","S10")])
    for path,location in ((a,b"/old/file"),(b,b"/new/file")):
        with h5py.File(path,"w") as h:
            h.create_dataset("hydro/data/flow",data=np.arange(600).reshape(300,2))
            h.create_dataset("hydro/input/oprule_time_series",data=np.array([(b"gate",location,b"/A/B/")],dtype=dtype))
    assert len(run.h5_equal(a,b))==2
    with h5py.File(b,"r+") as h:
        h["hydro/data/flow"][299,1]=0
    with pytest.raises(ValueError,match="dataset differs"):
        run.h5_equal(a,b)


def test_relocated_concentration_files_must_have_equal_bytes(tmp_path):
    a,b=tmp_path/"a",tmp_path/"b"
    a.mkdir();b.mkdir()
    (a/"input.dss").write_bytes(b"actual values")
    (b/"input.dss").write_bytes(b"different values")
    row={"NAME":"mtz","FILE":"/retired/input.dss","PATH":"/A/B/EC//1HOUR/F/"}
    assert run.canonical_table([row],"NODE_CONCENTRATION",a)!=run.canonical_table([row],"NODE_CONCENTRATION",b)


def test_primary_identity_duplicate_conflicts_and_flags_remain_explicit():
    row={"stationId":"MRZ","SENSOR_NUM":100,"durCode":"E","units":"uS/cm",
         "date":"2026-10-01 00:00","obsDate":"2026-10-01 00:00","value":123.,"dataFlag":"Q"}
    rows,duplicates=primary.merge_rows([[row],[row]],"MRZ",100,"E")
    assert duplicates==1
    t=primary.utc(row["date"])
    assert t==run.stamp("2026-10-01T08:00:00Z")
    assert primary.numeric(rows)=={t:123.}
    assert primary.series_stats(rows,t,t)["flag_counts"]=={"Q":1}
    with pytest.raises(ValueError,match="conflicting duplicate"):
        primary.merge_rows([[row],[{**row,"value":124.}]],"MRZ",100,"E")
    with pytest.raises(ValueError,match="identity"):
        primary.merge_rows([[row]],"MRZ",102,"E")


def test_primary_hourly_alternative_requires_all_four_actual_slots():
    values={0:1.,900:3.,1800:5.,2700:7.,3600:9.}
    assert primary.preceding_hour(values)=={3600:6.}
    del values[1800]
    assert primary.preceding_hour(values)=={}


def test_primary_pairs_use_exact_common_support_not_independent_daily_means():
    result,t,model,observed=primary.pair({900:20.,1800:1000.},{900:10.,2700:500.},0,86400)
    assert t.tolist()==[900]
    assert model.tolist()==[20.]
    assert observed.tolist()==[10.]
    assert result["matched_days"][0]["mean_difference"]==10.
    assert result["model_valid_in_window"]==result["reference_valid_in_window"]==2
