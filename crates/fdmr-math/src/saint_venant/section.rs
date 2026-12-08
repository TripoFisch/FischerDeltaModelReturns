//! A channel's cross-section and a pool's basin, as tables against water level.
//!
//! A cross-section is given by its top width and wetted perimeter at a rising
//! list of levels (as survey-derived tables are, such as DWR's virtual
//! cross-sections). Between two levels the width and the perimeter vary
//! linearly, so the area is the integral of the width: trapezoids, exact for
//! the table. Above the top level the banks are taken as vertical. A basin is
//! given by its surface area at a rising list of levels; its volume is the
//! integral of that area in the same way.

use std::fmt;

/// A table that cannot describe a section or a basin.
#[derive(Debug, Clone, PartialEq)]
pub struct TableError(pub String);

impl fmt::Display for TableError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for TableError {}

/// The properties of a cross-section at one water level.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Props {
    /// Flow area, m².
    pub area: f64,
    /// Top width, m: the rate the area grows with the level.
    pub width: f64,
    /// Wetted perimeter, m.
    pub perim: f64,
    /// The rate the wetted perimeter grows with the level.
    pub dperim: f64,
}

/// A cross-section: top width and wetted perimeter against water level.
#[derive(Debug, Clone, PartialEq)]
pub struct Section {
    z: Vec<f64>,
    width: Vec<f64>,
    perim: Vec<f64>,
    area: Vec<f64>,
}

fn check_levels(z: &[f64], what: &str) -> Result<(), TableError> {
    if z.len() < 2 {
        return Err(TableError(format!(
            "{what}: at least two levels are needed"
        )));
    }
    if z.iter().any(|v| !v.is_finite()) || z.windows(2).any(|w| w[1] <= w[0]) {
        return Err(TableError(format!(
            "{what}: levels must be finite and rising"
        )));
    }
    Ok(())
}

impl Section {
    /// A section from its table: levels `z` (m, rising), the top width and the
    /// wetted perimeter at each (m, not negative). The lowest level is the bed.
    ///
    /// # Errors
    /// A table with fewer than two levels, levels not rising, or a negative or
    /// missing width or perimeter.
    pub fn new(z: Vec<f64>, width: Vec<f64>, perim: Vec<f64>) -> Result<Self, TableError> {
        check_levels(&z, "section")?;
        if width.len() != z.len() || perim.len() != z.len() {
            return Err(TableError(
                "section: one width and one perimeter per level".into(),
            ));
        }
        if width
            .iter()
            .chain(&perim)
            .any(|v| !v.is_finite() || *v < 0.0)
        {
            return Err(TableError(
                "section: widths and perimeters must be finite and not negative".into(),
            ));
        }
        let mut area = vec![0.0; z.len()];
        for i in 1..z.len() {
            area[i] = area[i - 1] + f64::midpoint(width[i - 1], width[i]) * (z[i] - z[i - 1]);
        }
        Ok(Self {
            z,
            width,
            perim,
            area,
        })
    }

    /// A rectangular channel: bed level, width, and the height of the table
    /// (it carries on as vertical walls above it).
    ///
    /// # Panics
    /// If the width or the height is not positive.
    #[must_use]
    pub fn rectangular(bed: f64, width: f64, height: f64) -> Self {
        assert!(
            width > 0.0 && height > 0.0,
            "a rectangular section needs a positive width and height"
        );
        Self::new(
            vec![bed, bed + height],
            vec![width, width],
            vec![width, width + 2.0 * height],
        )
        .expect("a valid rectangle")
    }

    /// A trapezoidal channel: bed level, bottom width, side slope (horizontal
    /// per vertical) and the height of the table.
    ///
    /// # Panics
    /// If the bottom width is negative, the slope negative or the height not positive.
    #[must_use]
    pub fn trapezoidal(bed: f64, bottom: f64, side: f64, height: f64) -> Self {
        assert!(
            bottom >= 0.0 && side >= 0.0 && height > 0.0,
            "a trapezoid needs a bottom, a slope and a height"
        );
        let top = bottom + 2.0 * side * height;
        let bank = 2.0 * height * (1.0 + side * side).sqrt();
        Self::new(
            vec![bed, bed + height],
            vec![bottom, top],
            vec![bottom, bottom + bank],
        )
        .expect("a valid trapezoid")
    }

    /// Cross-section liquid properties beneath a floating ice roof (`#273`).
    ///
    /// At piezometric water-surface elevation `level` (m), the submerged ice
    /// underside sits at `z_underside = level - 0.90 * ice_cover * ice_thickness_m`,
    /// preserving liquid cross-sectional area by Archimedes' principle while
    /// adding `ice_cover * width` of ice-ceiling boundary to the wetted perimeter.
    #[must_use]
    pub fn props_under_ice(&self, level: f64, ice_cover: f64, ice_thickness_m: f64) -> Props {
        let f = ice_cover.clamp(0.0, 1.0);
        if f <= 0.0 || ice_thickness_m <= 0.0 {
            return self.props(level);
        }
        let draft = crate::ice::submerged_draft_m(f, ice_thickness_m);
        let under = self.props(level - draft);
        if under.area <= 0.0 {
            return under;
        }
        Props {
            area: under.area,
            width: under.width,
            perim: under.perim + f * under.width,
            dperim: under.dperim,
        }
    }

    /// The bed: the table's lowest level, m.
    #[must_use]
    pub fn bed(&self) -> f64 {
        self.z[0]
    }

    /// Exact fixed-width storage eligibility, checked at every table knot.
    #[cfg(feature = "hydraulic-midpoint")]
    #[allow(clippy::float_cmp)] // Eligibility is exact, not a near-rectangle fit.
    pub(crate) fn constant_width(&self) -> Option<f64> {
        let width = self.width[0];
        (width > 0.0 && self.width.iter().all(|&w| w == width)).then_some(width)
    }

    /// The section at water level `z`, m. At or below the bed the area is 0.
    #[must_use]
    pub fn props(&self, z: f64) -> Props {
        let n = self.z.len();
        if z <= self.z[0] {
            return Props {
                area: 0.0,
                width: self.width[0],
                perim: self.perim[0],
                dperim: 0.0,
            };
        }
        if z >= self.z[n - 1] {
            let dz = z - self.z[n - 1];
            return Props {
                area: self.area[n - 1] + self.width[n - 1] * dz,
                width: self.width[n - 1],
                perim: self.perim[n - 1] + 2.0 * dz,
                dperim: 2.0,
            };
        }
        let i = self.z.partition_point(|v| *v <= z) - 1;
        let h = self.z[i + 1] - self.z[i];
        let f = (z - self.z[i]) / h;
        let width = self.width[i] + f * (self.width[i + 1] - self.width[i]);
        let dperim = (self.perim[i + 1] - self.perim[i]) / h;
        Props {
            area: self.area[i] + f64::midpoint(self.width[i], width) * (z - self.z[i]),
            width,
            perim: self.perim[i] + f * (self.perim[i + 1] - self.perim[i]),
            dperim,
        }
    }
}

/// A pool's basin: surface area against water level, and the volume that
/// gives. Below the table the lowest area holds, above it the highest.
#[derive(Debug, Clone, PartialEq)]
pub struct Basin {
    z: Vec<f64>,
    area: Vec<f64>,
    vol: Vec<f64>,
}

impl Basin {
    /// A basin from its table: levels `z` (m, rising) and the surface area at each (m², positive).
    ///
    /// # Errors
    /// Fewer than two levels, levels not rising, or an area that is not positive.
    pub fn new(z: Vec<f64>, area: Vec<f64>) -> Result<Self, TableError> {
        check_levels(&z, "basin")?;
        if area.len() != z.len() || area.iter().any(|a| !a.is_finite() || *a <= 0.0) {
            return Err(TableError("basin: one positive area per level".into()));
        }
        let mut vol = vec![0.0; z.len()];
        for i in 1..z.len() {
            vol[i] = vol[i - 1] + f64::midpoint(area[i - 1], area[i]) * (z[i] - z[i - 1]);
        }
        Ok(Self { z, area, vol })
    }

    /// A basin of the same surface area at every level, m².
    ///
    /// # Panics
    /// If the area is not positive.
    #[must_use]
    pub fn uniform(area: f64) -> Self {
        Self::new(vec![0.0, 1.0], vec![area, area]).expect("a positive area")
    }

    /// Surface area at level `z`, m².
    #[must_use]
    pub fn surface(&self, z: f64) -> f64 {
        let n = self.z.len();
        if z <= self.z[0] {
            return self.area[0];
        }
        if z >= self.z[n - 1] {
            return self.area[n - 1];
        }
        let i = self.z.partition_point(|v| *v <= z) - 1;
        let f = (z - self.z[i]) / (self.z[i + 1] - self.z[i]);
        self.area[i] + f * (self.area[i + 1] - self.area[i])
    }

    /// Volume below level `z`, m³, from the table's lowest level (negative below it).
    #[must_use]
    pub fn volume(&self, z: f64) -> f64 {
        let n = self.z.len();
        if z <= self.z[0] {
            return self.area[0] * (z - self.z[0]);
        }
        if z >= self.z[n - 1] {
            return self.vol[n - 1] + self.area[n - 1] * (z - self.z[n - 1]);
        }
        let i = self.z.partition_point(|v| *v <= z) - 1;
        self.vol[i] + f64::midpoint(self.area[i], self.surface(z)) * (z - self.z[i])
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_trapezoid_has_the_textbook_area_and_perimeter() {
        // bottom 10 m, side slope 2:1, 3 m deep: A = (b + m y) y, P = b + 2 y sqrt(1 + m^2)
        let s = Section::trapezoidal(-5.0, 10.0, 2.0, 6.0);
        let p = s.props(-2.0);
        assert!((p.area - (10.0 + 2.0 * 3.0) * 3.0).abs() < 1e-9, "{p:?}");
        assert!((p.width - (10.0 + 2.0 * 2.0 * 3.0)).abs() < 1e-9);
        assert!((p.perim - (10.0 + 2.0 * 3.0 * 5f64.sqrt())).abs() < 1e-9);
        // above the table the banks are vertical
        let q = s.props(2.0);
        assert!((q.area - (s.props(1.0).area + 34.0)).abs() < 1e-9);
        assert_eq!(s.props(-6.0).area, 0.0);
    }

    #[test]
    fn a_basin_volume_integrates_its_area() {
        let b = Basin::new(vec![0.0, 2.0], vec![100.0, 300.0]).unwrap();
        // area 100 + 100 z: volume 100 z + 50 z^2
        assert!((b.volume(1.0) - 150.0).abs() < 1e-9);
        assert!((b.volume(3.0) - (400.0 + 300.0)).abs() < 1e-9);
        assert!((b.surface(0.5) - 150.0).abs() < 1e-9);
        assert!(Basin::new(vec![0.0, 0.0], vec![1.0, 1.0]).is_err());
    }
}
