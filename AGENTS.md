# Repository guidance

Apply this guidance across the repository. Before editing a project, read its
README, relevant BOM, and existing source or CAD generator. Follow the naming
and architecture already used by that project.

## STL files and hardware models

- Keep enclosure models under `hardware/` so firmware projects can share them.
  Use the existing hardware project directory for revisions of the same design.
- Follow the established part, revision, and orientation convention for new STL
  exports. Use lowercase names and underscores, with the form
  `<part>[_<variant>]_v<revision>_<orientation>.stl`.
- For the CR-V 2.8-inch TFT enclosure, follow
  [its existing guide](hardware/crv-tft-enclosure/README.md). Current examples
  include `front_v3_print.stl`, `base_v3_assembly.stl`, and
  `base_v3_vehicle.stl`. The matching insert uses
  `dash_insert_amps_v2_print.stl`.
- Retain established part names such as `front`, `base`, `floor`, and `cover`
  when revising those parts. Describe a new part using the project's vocabulary.
- Use `_print` for the intended print orientation, `_assembly` for the project's
  assembly coordinates, and `_vehicle` for vehicle coordinates when the project
  provides that export. Explain the coordinate frames in the README.
- Keep each part's revision and variant consistent across its orientation
  exports. Follow the existing project convention for fit checks and test
  coupons. For a new geometry revision, increment the design revision and
  retain earlier files needed to reproduce prior fit checks.
- Update generator output names, file references, validation reports, and README
  links together. Running the generator must reproduce the documented names.
- In the hardware README, identify the current files to print, quantities,
  orientation, compatible mating revisions, and required fasteners. Record
  modeled checks and physical print/fit results accurately.

## Reusable C++ firmware

- Always favor reusable components for common behavior. Inspect `shared/` and
  the other firmware projects before adding sensor, CAN, math, calibration,
  input, diagnostics, or display-transfer code.
- Extend an appropriate shared library when behavior is common across devices.
  Extract common code when an implementation would otherwise be copied into
  another project. Keep one maintained implementation of common logic.
- Declare shared libraries through each project's PlatformIO `lib_deps`, using
  the existing `symlink://../shared/<Library>` convention. Shared dependencies
  should resolve from `shared/` without importing another firmware's source
  directory.
- Keep device pins, dimensions, configuration, controls, and screen layout in
  the device project. Supply the settings or callbacks a shared component needs
  through a clear interface.
- Preserve existing behavior during refactoring, including persisted IDs and
  calibration formats, CAN mode and decoding, transfer budgets, and buffer
  ownership. Account for behavior differences between firmware versions when
  choosing what to share.
- Run the relevant existing native tests and build affected firmware consumers
  and supported configurations. Update the GitHub Actions matrix when a new
  consumer needs coverage. State which checks ran locally, in CI, or on hardware.

## README, BOM, and release upkeep

- Documentation is part of the change. Keep the affected project README current
  whenever firmware behavior, wiring, configuration, model revisions, build
  commands, or verification status changes.
- Every project README must link to its own BOM and relevant wiring,
  configuration, verification, release notes, and shared hardware documentation.
  Keep the root README's project links current.
- Review the affected BOM with every release and hardware change. Update part
  identifiers, quantities, specifications, fasteners, compatibility, and wiring
  details when they change. Use `docs/BOM.md` for firmware projects. Keep
  hardware assembly parts and fasteners in the existing hardware guide or BOM,
  and link between the relevant documents.
- Record unknown manufacturer, supplier, or part details as unknown. Verify
  replacement compatibility against the documented assembly.
- For a firmware release, update the project's `VERSION`, README title and
  current-release description, and `RELEASES.md` or its linked release notes in
  the same change. Review the BOM for continued accuracy. The shared
  `shared/pio_version.py` script supplies `GAUGE_FIRMWARE_VERSION` from `VERSION`
  for compiled banners.
- Follow the existing `<project>-v<major>.<minor>.<patch>` release-tag convention.
  Keep historical release notes and dated test evidence accurate while updating
  the current release information.
- Check relative links, anchors, and referenced files before completing the
  change. Document any build, bench, or vehicle verification still pending for
  that release.
