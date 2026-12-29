"""Complete the original 172-hour Nov 19 hydraulic warm-up from its own DSS inputs."""
import inspect
import numpy as np

from tp_switch import trace
import tp_hydro_demand as demand
from marsh import clock,sha,MC,save,HERE
from tp_sounding_check import source


def main():
    c="nov19"
    previous=source("tp-hydro-demand.json")[c]
    start,end=clock(c)
    first=trace(c,"nbase")["parameters"]["start"]
    assert (start+300-first)/3600==172.
    source_code=inspect.getsource(demand.read)
    for i,j in (("issue-7*86400+300","first"),("c+\"-flow.npz\"","c+\"-full-flow.npz\"")):
        assert source_code.count(i)==1
        source_code=source_code.replace(i,j)
    namespace={}
    exec(compile(source_code,"<full-input-window>","exec"),dict(vars(demand),first=first),namespace)
    updated=namespace["read"](c)
    path=MC/"tom-paine"/(c+"-flow.npz")
    assert sha(path)==previous["signature"]
    with np.load(path) as before,np.load(path.with_name("nov19-full-flow.npz")) as after:
        assert before.files==after.files
        for k in after.files:np.testing.assert_array_equal(before[k],after[k][48:])
    updated.update(previous=previous["signature"],shared_steps=6000,extra=48,first=int(first),start=start,end=end)
    save("tp-demand-nov19.json",updated)


if __name__=="__main__":main()
