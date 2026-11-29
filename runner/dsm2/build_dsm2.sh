#!/usr/bin/env bash
# Build DWR's DSM2 natively on Linux (Debian 13) with Intel oneAPI 2023.2.
#
# DSM2 is run as a separate GPL program (specification section 9.4): DWR's
# release, with two published patches to GTM, GPL as DSM2 is: gtm-sediment.patch
# (issue #16) and gtm-speed.patch (issue #38).
# This script only fetches public sources, builds DSM2's dependencies and runs
# DWR's own build. HEClib v6, which DWR does not publish on its own, comes from
# the HEClib source DWR includes in its public DSM2 8.1.2 source package.
#
# Usage: build_dsm2.sh [stage...]
#   stages: sources heclib klu loki hdf5 boost dsm2 dsstool   (default: all, in order)
# Each stage skips itself when its output already exists. Delete the output to redo it.
# Every archive is checked against its pinned SHA-256, and DSM2's clone against
# its pinned commit, before anything is extracted or built (issue #100).
set -euo pipefail

ROOT=${FDMR_DSM2_ROOT:-/srv/fdmr-data/dsm2}
SRC=$ROOT/sources
DEPS=$ROOT/build/deps          # becomes DSM2's deps/ folder
DSM2_TAG=v8.5.1
JOBS=${JOBS:-$(nproc)}
OVERLAY=${FDMR_HECLIB_OVERLAY:-$(cd "$(dirname "$0")" && pwd)/heclib-linux}
HERE=$(cd "$(dirname "$0")" && pwd)
UA="fdmr-runner"

DSM2_812_SRC_URL="https://data.cnra.ca.gov/dataset/039928f9-5b4c-47e9-9953-69aa7bf1fd66/resource/dbbffee8-7aa2-4795-a659-d3f20e16052a/download/dsm2_v8_1_2_src_revised.zip"
BOOST_URL="https://archives.boost.io/release/1.83.0/source/boost_1_83_0.tar.gz"
HDF5_URL="https://github.com/HDFGroup/hdf5/releases/download/hdf5-1_14_2/hdf5-1_14_2.tar.gz"
SUITESPARSE_URL="https://github.com/DrTimothyAldenDavis/SuiteSparse/archive/refs/tags/v4.0.2.tar.gz"
LOKI_URL="https://sourceforge.net/projects/loki-lib/files/Loki/Loki%200.1.7/loki-0.1.7.tar.gz/download"

# SHA-256 of each archive: hashed from the copies the first build downloaded
# (CT 705, /srv/fdmr-data/dsm2/sources, 25 Nov 2026), the build DSM2 runs from.
# Boost's also matches Boost's own published value
# (archives.boost.io/release/1.83.0/source/boost_1_83_0.tar.gz.json).
# SuiteSparse's is a tarball GitHub generates from the tag; if GitHub ever
# regenerates it differently, the check fails and the new archive must be
# compared by hand before its hash is changed here.
DSM2_812_SRC_SHA256=c07c0bc7cd30fc5bc9b73ff3ad37397e2ef3e4b39ffea049054bd53bbf6cf949
BOOST_SHA256=c0685b68dd44cc46574cce86c4e17c0f611b15e195be9848dfd0769a0a207628
HDF5_SHA256=120641d3ffedd4c730dc7862f544dc0d33382730841cebfcdc78fb9d0869b410
SUITESPARSE_SHA256=9fb7304721d89dc25eadaf67ed5f51d31575e4ac34d31dabf72e166a78aa9811
LOKI_SHA256=0f185478552009cd3f82a4ef3038fd6080d293308c15a6501284ba6092b21cf6
# The commit DSM2's tag points to (git ls-remote of the repository below,
# refs/tags/v8.5.1^{}, 28 Nov 2026), which is also the commit of the clone the
# first build used.
DSM2_REPO=https://github.com/CADWRDeltaModeling/dsm2.git
DSM2_COMMIT=c7e9f0cf812edb0bf42bc299b27d36aa626c5210

log() { printf '\n=== %s: %s\n' "$(date -u +%H:%M:%S)" "$*"; }
die() { printf '\nERROR: %s\n' "$*" >&2; exit 1; }

# verify FILE SHA256: stop the build unless FILE's SHA-256 is the pinned one.
verify() {
  [ -s "$1" ] || die "$1 is missing: run the sources stage"
  local got
  got=$(sha256sum "$1" | cut -d ' ' -f 1)
  [ "$got" = "$2" ] || die "$1 does not match its pinned SHA-256
  expected $2
  got      $got
Nothing was extracted. Delete the file to download it again; change the pin
only after checking the new archive by hand."
}

# fetch URL FILE SHA256: download FILE unless it is already there, then verify it.
# The download goes to FILE.part first, so a broken one never passes for FILE.
fetch() {
  if [ ! -s "$2" ]; then
    curl -sSfL -A "$UA" -o "$2.part" "$1"
    mv "$2.part" "$2"
  fi
  verify "$2" "$3"
}

# verify_dsm2: stop the build unless DSM2's clone is at the pinned commit.
verify_dsm2() {
  local got
  got=$(git -C "$SRC/dsm2" rev-parse HEAD) || die "$SRC/dsm2 is not a git clone: run the sources stage"
  [ "$got" = "$DSM2_COMMIT" ] || die "$SRC/dsm2 is at commit $got, not $DSM2_COMMIT ($DSM2_TAG)
Delete $SRC/dsm2 to clone it again; change the pin only after checking the tag by hand."
}

INTEL_COMPILER_VERSION=2023.2.4
INTEL_MKL_VERSION=2023.2.0

oneapi() {
  # Load the exact compiler and MKL versions, not oneAPI's "latest" link:
  # installing MKL also installs an older compiler runtime and moves "latest" to it.
  # The vars.sh scripts trip over `set -u`, so relax it while sourcing.
  set +u
  # shellcheck source=/dev/null  # Intel's own environment script, outside the repository
  . "/opt/intel/oneapi/compiler/$INTEL_COMPILER_VERSION/env/vars.sh" >/dev/null
  # shellcheck source=/dev/null  # Intel's own environment script, outside the repository
  . "/opt/intel/oneapi/mkl/$INTEL_MKL_VERSION/env/vars.sh" >/dev/null
  set -u
  export CC=icx CXX=icpx FC=ifx F77=ifx
  export PATH="$DEPS/hdf5-1.14.2/bin:$PATH"   # HDF5's h5cc and h5fc, for CMake's HDF5 finder
}

stage_sources() {
  log "fetching sources into $SRC"
  mkdir -p "$SRC" && cd "$SRC"
  fetch "$DSM2_812_SRC_URL" dsm2_v8_1_2_src.zip "$DSM2_812_SRC_SHA256"
  fetch "$BOOST_URL" boost_1_83_0.tar.gz "$BOOST_SHA256"
  fetch "$HDF5_URL" hdf5-1_14_2.tar.gz "$HDF5_SHA256"
  fetch "$SUITESPARSE_URL" SuiteSparse-4.0.2.tar.gz "$SUITESPARSE_SHA256"
  fetch "$LOKI_URL" loki-0.1.7.tar.gz "$LOKI_SHA256"
  [ -d dsm2 ] || git clone --quiet --depth 1 --branch "$DSM2_TAG" "$DSM2_REPO" dsm2
  verify_dsm2
  log "every archive matches its SHA-256, and DSM2 is at $DSM2_COMMIT"
  ls -la
}

stage_heclib() {
  local out=$DEPS/heclib-6/lib/libheclib.a
  [ -s "$out" ] && { log "heclib already built"; return; }
  log "building HEClib v6"
  oneapi
  verify "$SRC/dsm2_v8_1_2_src.zip" "$DSM2_812_SRC_SHA256"
  local w=$ROOT/build/heclib-work
  rm -rf "$w" && mkdir -p "$w/obj"
  unzip -q -o "$SRC/dsm2_v8_1_2_src.zip" 'third_party/heclib_vs2008/*' -d "$w/src"
  local h=$w/src/third_party/heclib_vs2008
  # This is HEClib's Windows edition. Its C file layer (heclib_c/*.c) and seven
  # Fortran routines use Windows-only calls; our Linux versions of those, in
  # heclib-linux/ beside this script, are compiled instead. heclib/intel_extra.for
  # only bridges Windows calling conventions and is not needed on Linux.
  # Subversion metadata is skipped.
  local windows_only='/(stdinc|crenam|waits|cdelet|cparms|tempname|sortfilesfort|intel_extra)\.for$'
  find "$h" -path '*/.svn' -prune -o -type f \( -iname '*.for' -o -iname '*.f' \) -print \
    | grep -viE "$windows_only" > "$w/fortran.txt"
  : > "$w/c.txt"
  cp "$OVERLAY"/*.f90 "$OVERLAY"/*.c "$w/"
  echo "$w/posix_io.c" >> "$w/c.txt"
  # Windows ignores the case of include names and Linux does not: gather every
  # header into one folder under its own, lower-case and upper-case names.
  mkdir -p "$w/include"
  find "$h" -path '*/.svn' -prune -o -type f -iname '*.h' -print | while read -r f; do
    b=$(basename "$f"); cp -f "$f" "$w/include/$b"
    cp -f "$f" "$w/include/${b,,}" 2>/dev/null || true; cp -f "$f" "$w/include/${b^^}" 2>/dev/null || true
  done
  local incs="-I$w/include"
  local failed=$w/failed.txt; : > "$failed"
  while read -r f; do
    o=$w/obj/$(echo "${f#$h/}" | tr '/' '_').o
    ifx -c -O2 -fpic -fixed -assume byterecl $incs "$f" -o "$o" 2>>"$w/fortran.log" || echo "$f" >> "$failed"
  done < "$w/fortran.txt"
  ifx -c -O2 -fpic "$w/linux_helpers.f90" -o "$w/obj/linux_helpers.o" 2>>"$w/fortran.log" || echo "$w/linux_helpers.f90" >> "$failed"
  while read -r f; do
    o=$w/obj/$(echo "${f#$h/}" | tr '/' '_').o
    icx -c -O2 -fpic $incs "$f" -o "$o" 2>>"$w/c.log" || echo "$f" >> "$failed"
  done < "$w/c.txt"
  echo "compiled: $(ls "$w/obj" | wc -l)  failed: $(wc -l < "$failed")"
  if [ -s "$failed" ]; then
    echo "files that did not compile (see $w/fortran.log and $w/c.log):"; cat "$failed"
    return 1
  fi
  mkdir -p "$(dirname "$out")"
  ar rcs "$out" "$w"/obj/*.o
  log "heclib: $out"
}

stage_klu() {
  local out=$DEPS/suitesparse-4.0.2/lib/libKLU.a
  [ -s "$out" ] && { log "KLU already built"; return; }
  log "building KLU (SuiteSparse 4.0.2) as one libKLU.a"
  oneapi
  verify "$SRC/SuiteSparse-4.0.2.tar.gz" "$SUITESPARSE_SHA256"
  local w=$ROOT/build/klu-work
  rm -rf "$w" && mkdir -p "$w/obj" && tar -xzf "$SRC/SuiteSparse-4.0.2.tar.gz" -C "$w"
  local s; s=$(find "$w" -maxdepth 1 -type d -name 'SuiteSparse*' | head -1)
  local inc="-I$s/SuiteSparse_config -I$s/AMD/Include -I$s/COLAMD/Include -I$s/BTF/Include -I$s/KLU/Include"
  icx -c -O2 -fpic $inc "$s/SuiteSparse_config/SuiteSparse_config.c" -o "$w/obj/ss_config.o"
  # AMD, COLAMD, BTF and KLU are each built in int and long variants, as their own Makefiles do.
  for lib in AMD COLAMD BTF KLU; do
    for f in "$s/$lib"/Source/*.c; do
      b=$(basename "$f" .c)
      icx -c -O2 -fpic $inc "$f" -o "$w/obj/${lib}_${b}_i.o"
      icx -c -O2 -fpic $inc -DDLONG "$f" -o "$w/obj/${lib}_${b}_l.o"
    done
  done
  mkdir -p "$(dirname "$out")" "$DEPS/suitesparse-4.0.2/include"
  ar rcs "$out" "$w"/obj/*.o
  cp "$s"/SuiteSparse_config/*.h "$s"/{AMD,COLAMD,BTF,KLU}/Include/*.h "$DEPS/suitesparse-4.0.2/include/"
  log "KLU: $out"
}

stage_loki() {
  [ -f "$DEPS/loki-0.1.7/include/loki/LokiTypeInfo.h" ] && { log "Loki already in place"; return; }
  log "unpacking Loki 0.1.7 (headers only)"
  verify "$SRC/loki-0.1.7.tar.gz" "$LOKI_SHA256"
  mkdir -p "$DEPS" && tar -xzf "$SRC/loki-0.1.7.tar.gz" -C "$DEPS"
}

stage_hdf5() {
  [ -f "$DEPS/hdf5-1.14.2/lib/libhdf5_fortran.a" ] && { log "HDF5 already built"; return; }
  log "building HDF5 1.14.2 with C, high-level and Fortran libraries (static)"
  oneapi
  verify "$SRC/hdf5-1_14_2.tar.gz" "$HDF5_SHA256"
  local w=$ROOT/build/hdf5-work
  rm -rf "$w" && mkdir -p "$w" && tar -xzf "$SRC/hdf5-1_14_2.tar.gz" -C "$w"
  local s; s=$(find "$w" -maxdepth 2 -name configure -printf '%h\n' | head -1)
  cd "$s"
  ./configure --quiet --prefix="$DEPS/hdf5-1.14.2" --enable-fortran --enable-hl \
    --disable-shared --enable-static --with-pic --disable-tests --disable-tools
  make -s -j "$JOBS" && make -s install
}

stage_boost() {
  [ -f "$DEPS/boost_1_83_0/stage/lib/libboost_system.a" ] && { log "Boost already built"; return; }
  log "building Boost 1.83.0 (filesystem, regex, system, test; static)"
  verify "$SRC/boost_1_83_0.tar.gz" "$BOOST_SHA256"
  mkdir -p "$DEPS" && tar -xzf "$SRC/boost_1_83_0.tar.gz" -C "$DEPS"
  cd "$DEPS/boost_1_83_0"
  ./bootstrap.sh --with-libraries=filesystem,regex,system,test >/dev/null
  # Built with GCC: icpx shares GCC's C++ library and calling conventions.
  ./b2 -j "$JOBS" -d0 toolset=gcc link=static runtime-link=shared threading=multi variant=release cxxflags=-fPIC stage
}

stage_dsm2() {
  log "building DSM2 $DSM2_TAG"
  oneapi
  verify_dsm2
  local d=$SRC/dsm2
  rm -f "$d/deps/deps"   # left by an earlier version of this script
  cd "$d"
  # GTM's suspended sediment set by settling velocity and critical shear stress,
  # with a bed of settled sediment only (issue #16), and a cross-section lookup
  # that stops at its first match (issue #38; it changes no result). Each patch
  # says what and why.
  local p
  for p in gtm-sediment.patch gtm-speed.patch; do
    if git apply --check "$HERE/$p" 2>/dev/null; then
      git apply "$HERE/$p" && log "applied $p"
    else
      git apply --reverse --check "$HERE/$p" 2>/dev/null && log "$p already applied" \
        || { echo "$p does not apply to DSM2 $DSM2_TAG"; return 1; }
    fi
  done
  cmake -E remove_directory build && cmake -E make_directory build && cd build
  # DSM2's own deps/ folder holds DWR's scripts, so every library's location is
  # passed explicitly. CMake 3.27+ also ignores the upper-case BOOST_ROOT that
  # linux_options.cmake sets.
  cmake -C ../linux_options.cmake -G "Unix Makefiles" -DCMAKE_BUILD_TYPE:STRING=Release \
    -DHEClib_ROOT="$DEPS/heclib-6" -DKLU_ROOT="$DEPS/suitesparse-4.0.2" \
    -DLoki_ROOT="$DEPS/loki-0.1.7" -DHDF5_ROOT="$DEPS/hdf5-1.14.2" \
    -DCMAKE_POLICY_DEFAULT_CMP0144=NEW -DCMAKE_POLICY_DEFAULT_CMP0167=OLD \
    -DBoost_ROOT="$DEPS/boost_1_83_0" -DBoost_INCLUDE_DIR="$DEPS/boost_1_83_0" \
    -DBoost_LIBRARY_DIR="$DEPS/boost_1_83_0/stage/lib" -DBoost_USE_STATIC_LIBS=ON \
    -DHDF5_C_COMPILER_EXECUTABLE="$DEPS/hdf5-1.14.2/bin/h5cc" \
    -DHDF5_Fortran_COMPILER_EXECUTABLE="$DEPS/hdf5-1.14.2/bin/h5fc" \
    -DCMAKE_EXE_LINKER_FLAGS="-Wl,--disable-new-dtags,-rpath,/opt/intel/oneapi/compiler/$INTEL_COMPILER_VERSION/linux/compiler/lib/intel64_lin" \
    .. > "$ROOT/build/dsm2-cmake.log" 2>&1 \
    || { tail -40 "$ROOT/build/dsm2-cmake.log"; return 1; }

  # HYDRO and QUAL are used (specification section 7.2), and GTM for suspended
  # sediment (issue #16). The rpath above
  # records where Intel's runtime libraries are, so the programs run without
  # oneAPI's environment. --disable-new-dtags makes it an RPATH rather than a
  # RUNPATH, so Intel's own libraries find each other too. (-static-intel would
  # force a fully static link, which the system's shared zlib does not allow.)
  local targets="hydro qual gtm" mlog=$ROOT/build/dsm2-make.log
  if ! cmake --build . --target $targets -j "$JOBS" > "$mlog" 2>&1; then
    # ifx 2023.2.4 crashes (an internal compiler error) on gtm/gtm_subs.f90 at every
    # optimisation level. The classic ifort compiler, in the same oneAPI release,
    # compiles it against the modules ifx has already built. Compile that one file
    # with ifort, put the object where the build expects it, and carry on.
    grep -q 'gtm_subs.f90.*Internal compiler error' "$mlog" \
      || { grep -nE 'error|Error' "$mlog" | head -40; return 1; }
    log "ifx crashed on gtm_subs.f90; compiling that file with ifort"
    local obj=dsm2/src/gtm/CMakeFiles/gtm_main.dir/gtm_subs.f90.o
    local cmd
    cmd=$(make -n -f dsm2/src/gtm/CMakeFiles/gtm_main.dir/build.make "$obj" 2>/dev/null | grep -E 'ifx .*gtm_subs\.f90' | head -1)
    [ -n "$cmd" ] || { echo "could not find the compile command for gtm_subs.f90"; return 1; }
    # The command starts with `cd` into the gtm folder; run it in a subshell.
    ( eval "$(echo "$cmd" | sed -E 's#(/[^ ]*/)?ifx #ifort -diag-disable=10448 #')" )
    touch "$obj"
    cmake --build . --target $targets -j "$JOBS" > "$mlog" 2>&1 \
      || { grep -nE 'error|Error|undefined reference' "$mlog" | head -40; return 1; }
  fi
  mkdir -p "$ROOT/bin" && cp dsm2/hydro dsm2/qual dsm2/gtm "$ROOT/bin/"
  # Check the programs start with an empty environment. `hydro -v` exits non-zero.
  env -i "$ROOT/bin/hydro" -v 2>&1 | head -1 || true
  env -i "$ROOT/bin/qual" -v 2>&1 | grep DSM2 || true
  ls -la "$ROOT/bin"
}

stage_dsstool() {
  # dsstool: the model runner's way to read and write DSS files (dsstool.f90).
  oneapi
  local out="$ROOT/bin/dsstool" lib="$DEPS/heclib-6/lib/libheclib.a"
  [ -x "$out" ] && [ "$out" -nt "$(dirname "$0")/dsstool.f90" ] && { log "dsstool: already built"; return; }
  log "dsstool"
  mkdir -p "$ROOT/bin"
  ifx -O2 -assume byterecl "$(cd "$(dirname "$0")" && pwd)/dsstool.f90" "$lib" -o "$out"     -Wl,--disable-new-dtags,-rpath,/opt/intel/oneapi/compiler/$INTEL_COMPILER_VERSION/linux/compiler/lib/intel64_lin
  log "dsstool: $out"
}

stages=("$@"); [ ${#stages[@]} -eq 0 ] && stages=(sources heclib klu loki hdf5 boost dsm2 dsstool)
for s in "${stages[@]}"; do "stage_$s"; done
log "done: ${stages[*]}"
