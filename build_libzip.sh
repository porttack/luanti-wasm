#!/bin/bash -eux

source common.sh

unpack_source libzip

pushd "$BUILD_DIR/libzip"

# libzip uses zlib
export CPPFLAGS="${CPPFLAGS-} -I${INSTALL_DIR}/include --use-port=zlib"
export CFLAGS="$CFLAGS --use-port=zlib"
export LDFLAGS="$LDFLAGS -L${INSTALL_DIR}/lib --use-port=zlib"

# Static library only, as for curl and zstd. A shared libzip.so cannot link the static zlib.
emcmake cmake \
    -DBUILD_SHARED_LIBS=OFF \
    -DCMAKE_INSTALL_PREFIX="$INSTALL_DIR" \
    .

emmake make
emmake make install

echo "libzip OK"
