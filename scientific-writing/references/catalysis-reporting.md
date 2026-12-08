# Reporting heterogeneous catalysis (CO2 hydrogenation focus)

## Catalyst naming and synthesis
- Define a naming convention once: components, what the numbers mean (wt %, mol %, atomic ratio), support, calcination temperature. Use it the same way in text, figures, tables and SI.
- Synthesis: method (impregnation, co-precipitation, sol−gel...), precursors with purity and supplier (table in SI), amounts, solvent, stirring, drying and calcination (T, time, ramp, atmosphere), order of steps. "Used without further purification".
- Measured composition (ICP-OES/AES, XRF) vs nominal, when available.

## Characterization (each technique)
- Instrument and model, source/radiation, key settings (scan range, step, resolution, number of scans), sample preparation, pretreatment.
- Typical set: XRD (phases, crystallite size by Scherrer with stated peak), N2 physisorption (BET area, pore volume), H2-TPR, CO2-TPD/H2-TPD, XPS (calibration, e.g., C 1s 284.8 eV), STEM/HAADF-EDS, XAS (beamline, proposal number, edges, mode, fitting software and version, fit parameters with uncertainty), Mössbauer for Fe, in situ/operando DRIFTS/XAS/AP-XPS/Raman (cell, gas, P, T, time).
- Show fresh, reduced/activated and spent states when phases change (Fe carbides/oxides in CO2 FTS).
- Peak assignments must be cited.

## Reaction testing
- Reactor type and dimensions, catalyst mass and sieve fraction, dilution, thermocouple position.
- Pretreatment (gas, flow, T, time, P).
- Feed composition with internal standard, total flow, P, T range, space velocity with units (WHSV in mL or L g_cat^−1 h^−1; GHSV in h^−1), time on stream at which data were taken and how steady state was judged.
- Product analysis: GC model, columns, detectors (TCD/FID), heated lines or cold trap for liquids, offline analysis of liquid/wax phases.
- Equations, numbered, for every reported quantity:
  - CO2 conversion: X_CO2 = (n_CO2,in − n_CO2,out)/n_CO2,in × 100%
  - Carbon-based selectivity: S_i = n_i c_i / Σ(n_j c_j) × 100% (c = carbon number). State whether CO is included or selectivities are on a CO-free basis.
  - Yield = X × S; space-time yield STY_i in mmol (or g) g_cat^−1 h^−1.
  - Carbon balance (report it; acceptable is usually ≥ 95%).
  - For hydrocarbons: chain-growth probability α from the ASF plot; olefin/paraffin ratio; C5+ selectivity; liquid fuel fraction.
- Rates per mass, per metal, or TOF (state how active sites were counted). For TOF or intrinsic kinetics, show differential conversion (< 10−15%) and absence of heat/mass-transfer limits (Weisz−Prater, Mears criteria, or varying particle size/flow).
- Thermodynamic equilibrium conversion at the conditions, when relevant.

## Reliability
- Repeat runs and batches: report mean ± SD with n, or show replicate data. State the reproducibility of the GC analysis.
- Stability: time-on-stream plot with conversion, selectivity and STY; give duration; describe deactivation and spent-catalyst analysis.
- Controls: blank reactor, bare support, catalysts missing one component each (the model paper's key validation), physical mixtures for tandem systems.
- Benchmark vs literature in a table with full conditions (T, P, H2/CO2, space velocity, TOS). Compare like with like; flag where conditions differ.

## Mechanistic claims
- State what each experiment shows directly and what is inferred. Use "consistent with", "suggests" for indirect evidence.
- Link intermediates (e.g., formate, carbonate, ethoxy, CO*) to the reaction with time-resolved or isotope (13CO2, D2) data where possible.
- DFT: functional, dispersion correction, cutoff, k-points, smearing, convergence criteria, slab model and size, software version; coordinates in SI.

## Safety
- High-pressure H2, CO (toxic) and CO2: note precautions in the Experimental Section if anything unusual (JACS requires stating significant hazards). Note toxic elements in the element pool (Cd, etc.) if used.

## Units and style
- "360 °C", "4 MPa", "mL min^−1", "g_cat" subscript, "wt %", "H2/CO2 = 3/1", "h" (not hr), "TOS". Chemical formulas with subscripts (CO2, ZrO2, CeO2−ZrO2).
