# The bitwhiz charter

What bitwhiz is, what it is not, and what it accepts. Adopted December 2026,
with the v2 branch (`doc/design/v2.md`).

## What bitwhiz is

A one-dimensional, planar, Lagrangian hydrocode for shock and detonation
physics, written for teaching and verification, and a home for open-source
burn models, each written down in full and checked in the open. It solves
one physics contract:

- a **Mie–Grüneisen solid** with a temperature;
- **ideal-gas products**;
- the **one-density, one-temperature closure** between them;
- **rate laws** for the burn;
- two methods: **AV** (artificial viscosity) and **RS** (Godunov's method
  with an acoustic Riemann solver).

The *Theory and Verification Manual* (`doc/manual/`) derives every equation
the code computes and links each one to the routine that computes it and the
test that checks it.

## What bitwhiz is not

Other equations of state (JWL, Birch–Murnaghan and the rest), strength,
gases, and more than one dimension are outside its scope. That is a choice,
not an oversight: a small, fixed contract is what lets every line be
derived, traced and checked.

bitwhiz is licensed under the Apache License 2.0. Anyone may take it and add
what it leaves out, under the license's terms. The manual's interface
contract shows where the seams are.

## What it accepts

- new **rate laws**, each with its derivation, its deck keys, its check
  script and its section of the manual;
- **distributions** of material parameters;
- **verification**: tests, exact solutions, reference data.

## Promises to its users

1. **No Python needed to run it.** The kernel and a deck run bitwhiz on any
   machine with a Fortran compiler, and the kernel writes output a person
   can use: the tracer CSV, the heartbeat and the run log.
2. **Pictures and movies come from Python.** In the nanoHUB notebook they
   are drawn automatically after Run.
3. **Bit for bit.** The same deck gives the same numbers on every build. A
   change meant to change no answer must reproduce the reference release
   exactly (`make parity`). A change meant to change answers says so, and
   moves the reference on purpose.
4. **Every equation traced.** No equation enters the code without its
   derivation in the manual and a test.
