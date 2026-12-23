#!/bin/bash
set -e
export PATH=/opt/bananative-env/bin:$PATH
cd /opt/peanuts-work/kirby-game/src-cn
cmake -S native/modules -B build-android -G Ninja \
  -DEDEN_SOURCE_ROOT=/opt/peanuts-work/eden-sdk -DEDEN_CPM_CACHE=/opt/peanuts-work/kirby-game/cpm-cache \
  -DCMAKE_TOOLCHAIN_FILE="/opt/peanuts-work/android-sdk/ndk/28.2.13676358/build/cmake/android.toolchain.cmake" \
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-24 -DANDROID_STL=c++_static \
  -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF 2>&1 | tail -5
cmake --build build-android --parallel 4 --target dsmod-kfl 2>&1 | tail -20
find build-android -name "01004D300C5AE000.so" -ls
echo BUILD_DONE
