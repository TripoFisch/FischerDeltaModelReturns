"""Structural raw-ocean replacement; original control-reference gates stay fixed."""
import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_field
from tools.validation.coastal_flux_e4.probe import Inputs, diagnostics
from tools.validation.coastal_join_constraints.method import Constrained


class ReferenceFields(tuple):
    def __new__(cls, fields, control_velocity):
        value = super().__new__(cls, fields)
        value.control_velocity = control_velocity
        return value


class RawInputs(Inputs):
    def fields(self, index, fraction=0.):
        control = super().fields(index, fraction)
        def value(name):
            array = self.values[name]
            return np.asarray(array[index], float) if fraction == 0 else interpolate_field(array[index], array[index+1], fraction)
        h = self.bed+value("coast_raw_level")
        u = np.c_[value("coast_raw_u"), value("coast_raw_v")]
        if np.min(h) < .1 or not np.isfinite(h).all() or not np.isfinite(u).all():
            raise ValueError("Raw coast must retain original finite wet support")
        return ReferenceFields((h, u, control[2], control[3]), control[1])


class RawConstrained(Constrained):
    @staticmethod
    def limits(fields, model):
        return Constrained.limits((fields[0], fields.control_velocity), model)


def raw_diagnostics(inputs, fields, psi):
    result = diagnostics(inputs, fields, psi)
    result["raw_reference"] = {key: result[key] for key in ("control_max_speed_m_s", "control_max_gradient_s_inv",
        "max_speed_ratio", "max_gradient_ratio", "max_tangent_jump_over_control_max_speed")}
    speed, gradient, _ = RawConstrained.limits(fields, inputs.model)
    speed, gradient = speed/2, gradient/2
    result.update(control_max_speed_m_s=speed, control_max_gradient_s_inv=gradient,
        max_speed_ratio=result["analytic_max_speed_m_s"]/speed,
        max_gradient_ratio=result["analytic_max_interior_gradient_s_inv"]/gradient,
        max_tangent_jump_over_control_max_speed=result["max_tangent_jump_m_s"]/speed,
        baseline="Raw remapped WCOFS replaces the legacy coastal current correction; gates reference original control.")
    result["gates"].update(speed=result["max_speed_ratio"] <= 2, gradient=result["max_gradient_ratio"] <= 2,
        tangent_jump=result["max_tangent_jump_over_control_max_speed"] <= 1)
    result["spatial_trace"]["raw"] = result["spatial_trace"].pop("control")
    return result
