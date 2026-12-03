# Research status

**Status date:** 3 December 2026\
**Project stage:** computational concept and preliminary mechanical topology audit; no physical demonstrator

## Objective

Investigate an SG3-derived tetrahedral architecture as a candidate platform for architected ceramic or carbon materials. The first scientific gate is a reproducible comparison against established lattice geometries at matched relative density, characteristic feature size and loading protocol.

## Results now included in this repository

- Exact recursive SG3 graph construction and ideal coordinates are referenced from the linked RFT-SIRM baseline.
- A central-force rigidity matrix has numerical rank \(3V-6\) for levels 1–3.
- An exact SymPy body-joint constraint matrix for four rigid tetrahedral subframeworks has rank 18 and a nonzero 18-by-18 minor.
- Removing one level-1 bar adds one internal infinitesimal mechanism.
- A first-order beam-volume estimate is recorded with explicit assumptions and omissions.

These are graph-theoretic and kinematic calculations. The inductive all-level argument is not yet Lean-formalized or independently reviewed. The density estimate excludes node volumes, fillets, shell surfaces and member overlaps.

## Evidence not yet established

- CAD with finite member radii, fillets, shells and manufacturing tolerances.
- Mesh-converged linear and nonlinear finite-element analysis.
- A validated constitutive and fracture model for a selected material.
- A matched-density benchmark against octet, Diamond or I-WP architectures.
- A fabricated E-SG3 sample or measured stress-strain data.
- Any patent filing or grant specific to E-SG3.

## Design variants

E-SG3-T, E-SG3-S and E-SG3-I are research directions. The shell and interpenetrating variants have not yet been reduced to dimensioned CAD or a validated fabrication process. No property or superiority claim is made for them.

## Publication boundary

This public repository now includes the preliminary research note, rigidity script, numerical results, topology drawing and preliminary patent disclosure. Their publication date and contents should be recorded as public disclosures. The patent disclosure is not a patent application and does not establish a filing date.
