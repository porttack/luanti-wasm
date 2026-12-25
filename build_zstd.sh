#!/bin/bash -eux

source common.sh

pushd "$BUILD_DIR"
rm -rf zstd-build
mkdir zstd-build

pushd zstd-build

# makefile can't handle parallelism
export MAKEFLAGS=""

export CFLAGS="$CFLAGS -D_POSIX_SOURCE=1"
export CXXFLAGS="$CXXFLAGS -D_POSIX_SOURCE=1"
# Static library only. A shared libzstd.so next to libzstd.a gets picked first by the
# linker, and then programs that configure and test libarchive cannot run (macOS's newer
# CMake builds the shared one for Emscripten; an older CMake does not).
emcmake cmake \
  -DZSTD_BUILD_SHARED=OFF \
  -DCMAKE_INSTALL_PREFIX="$INSTALL_DIR" \
  "$SOURCES_DIR/zstd/build/cmake"

emmake make
emmake make install

echo "zstd OK"
