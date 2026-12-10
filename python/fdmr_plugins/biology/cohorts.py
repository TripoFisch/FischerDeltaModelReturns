"""Age-structured cohort bioaccumulation, somatic growth dilution, and multi-label
provenance tracking for long-lived aquatic organisms (BioSideCar, v1.8.0).

Format-free and place/species-free (zero region names or hardcoded guilds):
  1. `CohortBioaccumulator`: tracks per-cohort body burden `B_a(t)` (`mass/individual`)
     alongside von Bertalanffy allometric somatic growth `W_a(t)` (`mass/individual`),
     Arrhenius physiological clearance `k_e(T)`, annual cohort promotion with clean
     age-0 recruitment, AND survival-only trajectories for tagged/recaptured individuals
     present at a specified mark step (Blanchfield et al. 2022, ref:chapra1997).
  2. `benthic_phase_lag_days`: exact linear biokinetic harmonic phase lag
     `arctan(omega / k_e) / omega` (days) between periodic dietary/water exposure
     and filter-feeder tissue response (Luoma and Rainbow 2005).
"""
from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np


def benthic_phase_lag_days(ke_per_day: float, period_days: float = 365.0) -> float:
    """Analytical seasonal phase lag `arctan(omega / k_e) / omega` (days) for a
    first-order biokinetic accumulator driven at period `period_days`."""
    if ke_per_day <= 0.0:
        raise ValueError("ke_per_day must be > 0")
    omega = 2.0 * math.pi / float(period_days)
    return math.atan(omega / float(ke_per_day)) / omega


@dataclass
class CohortParams:
    """Allometric von Bertalanffy growth, mortality, and biokinetic parameters."""

    n_ages: int = 15
    l_inf_mm: float = 650.0
    k_vb_per_yr: float = 0.18
    age_offset_yr: float = 0.30
    weight_a_g: float = 6.5e-6
    weight_b: float = 3.05
    min_weight_g: float = 10.0
    mortality_per_yr: float = 0.25
    adult_min_age: int = 3
    adult_max_age: int = 13
    assimilation_efficiency: float = 0.80
    ration_ref_g_g_day_10c: float = 0.0085
    ration_ref_weight_g: float = 200.0
    ration_allometric_exp: float = -0.22
    ke_phys_per_day_10c: float = 0.00034
    theta: float = 1.045

    def weight_at_age_g(self, age_yr: float) -> float:
        l_mm = self.l_inf_mm * (1.0 - math.exp(-self.k_vb_per_yr * max(0.25, age_yr + self.age_offset_yr)))
        return max(self.min_weight_g, self.weight_a_g * (l_mm ** self.weight_b))


class CohortBioaccumulator:
    """Age-structured body-burden & growth-dilution integrator separating population
    cohort turnover from individual physiological clearance."""

    def __init__(self, params: CohortParams) -> None:
        self.params = params
        self.burdens = np.zeros(params.n_ages, dtype=float)
        self.abundance = np.array([math.exp(-params.mortality_per_yr * a) for a in range(params.n_ages)], dtype=float)
        self.day_in_year = 0.0

    def step_day(self, prey_conc: float, water_temp_c: float, dt_days: float = 1.0) -> None:
        p = self.params
        tf = p.theta ** (float(water_temp_c) - 10.0)
        ke = p.ke_phys_per_day_10c * tf
        decay = math.exp(-ke * dt_days)
        frac_yr = (self.day_in_year % 365.0) / 365.0

        for a in range(p.n_ages):
            w_a = p.weight_at_age_g(a + frac_yr)
            ir_a = p.ration_ref_g_g_day_10c * ((w_a / p.ration_ref_weight_g) ** p.ration_allometric_exp) * tf
            intake = p.assimilation_efficiency * (ir_a * w_a) * float(prey_conc)
            self.burdens[a] = self.burdens[a] * decay + intake * dt_days

        self.day_in_year += dt_days

    def promote_year(self, recruit_burden: float = 0.0) -> None:
        """Advance cohorts by one year (`a -> a + 1`) and introduce age-0 recruits."""
        self.burdens[1:] = self.burdens[:-1]
        self.burdens[0] = float(recruit_burden)
        self.day_in_year = 0.0

    def concentrations(self) -> np.ndarray:
        p = self.params
        frac_yr = (self.day_in_year % 365.0) / 365.0
        ws = np.array([p.weight_at_age_g(a + frac_yr) for a in range(p.n_ages)], dtype=float)
        return self.burdens / ws

    def adult_population_mean_conc(self) -> float:
        p = self.params
        sl = slice(p.adult_min_age, min(p.n_ages, p.adult_max_age + 1))
        w_ab = self.abundance[sl] / np.sum(self.abundance[sl])
        return float(np.sum(w_ab * self.concentrations()[sl]))

    def project_tagged_individual(
        self,
        initial_age_yr: float,
        initial_burden: float,
        prey_daily: np.ndarray,
        temp_daily: np.ndarray,
        dt_days: float = 1.0,
    ) -> tuple[float, float]:
        """Follow one marked surviving individual (`initial_age_yr`, `initial_burden`)
        forward over `(prey_daily, temp_daily)` with zero cohort replacement.
        Returns `(final_concentration, final_burden)`."""
        p = self.params
        b = float(initial_burden)
        age = float(initial_age_yr)
        for cp, tc in zip(prey_daily, temp_daily):
            tf = p.theta ** (float(tc) - 10.0)
            ke = p.ke_phys_per_day_10c * tf
            w_now = p.weight_at_age_g(age)
            ir_now = p.ration_ref_g_g_day_10c * ((w_now / p.ration_ref_weight_g) ** p.ration_allometric_exp) * tf
            b = b * math.exp(-ke * dt_days) + p.assimilation_efficiency * (ir_now * w_now) * float(cp) * dt_days
            age += dt_days / 365.0
        w_end = p.weight_at_age_g(age)
        return b / w_end, b
