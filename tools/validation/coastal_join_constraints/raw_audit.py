"""Independent continuous audit of the raw replacement against original gates."""
import numpy as np

from tools.validation.coastal_join_constraints.audit import CartesianAudit, main
from tools.validation.coastal_join_constraints.raw_method import RawInputs


class RawCartesianAudit(CartesianAudit):
    def evaluate(self, psi, fields):
        result = super().evaluate(psi, fields)
        result["raw_reference_ratios"] = {name: result[name] for name in ("speed_ratio", "gradient_ratio", "tangent_ratio")}
        control_u = fields.control_velocity
        control_speed = float(np.linalg.norm(control_u, axis=1).max())
        control_derivative = np.einsum("tij,tjv->tiv", self.affine_inverse, control_u[self.m.tri])[:, 1:].transpose(0, 2, 1)/self.scale[:, None, None]
        control_gradient = float(np.linalg.norm(control_derivative, axis=(1, 2)).max())
        raw_speed = float(np.linalg.norm(fields[1], axis=1).max())
        result["speed_ratio"] = result["max_speed_m_s"]/control_speed
        result["gradient_ratio"] = result["max_gradient_s_inv"]/control_gradient
        result["tangent_ratio"] *= raw_speed/control_speed
        result["all_original_gates_pass"] = (result["max_flux_error_m3_s"] <= .01 and result["max_first_moment_error_m3_s"] <= .01
            and result["speed_ratio"] <= 2 and result["gradient_ratio"] <= 2 and result["tangent_ratio"] <= 1)
        return result


if __name__ == "__main__":
    main(RawInputs, RawCartesianAudit)
