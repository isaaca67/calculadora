
[app]

title = Calculadora Kivy

package.name = calculadorakivy
package.domain = org.yavirac

source.dir = .
source.include_exts = py,json,kv,png,jpg,atlas

version = 1.0

requirements = python3,kivy
p4a.branch = develop

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 24
android.ndk_api = 24

android.archs = arm64-v8a

android.sdk_path = /usr/local/lib/android/sdk
android.ndk_path = /usr/local/lib/android/sdk/ndk/27.3.13750724

android.skip_update = True
android.accept_sdk_license = True
android.private_storage = True
