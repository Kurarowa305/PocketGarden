"""Build a standalone, locally debug-signed APK with Android SDK 36 and Pillow."""
from pathlib import Path
from subprocess import run
import os
import shutil
import tempfile
import zipfile
from PIL import Image

root = Path(__file__).resolve().parent
sdk = Path(os.environ.get("ANDROID_HOME", Path.home() / "Android/Sdk"))
tools = sdk / "build-tools/36.0.0"
android = sdk / "platforms/android-36/android.jar"
keys = Path.home() / ".android/slumber-garden-prototype.keystore"
keys.parent.mkdir(exist_ok=True)
if not keys.exists():
    run(["keytool","-genkeypair","-keystore",keys,"-storepass","android","-keypass","android","-alias","prototype","-keyalg","RSA","-validity","10000","-dname","CN=Slumber Garden Prototype"],check=True)
out = root / "build/Slumber-Garden.apk"
out.parent.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as temp:
    w = Path(temp)
    shutil.copytree(root / "web", w / "assets")
    shutil.copytree(root / "res", w / "res")
    draw = w / "res/drawable-nodpi"
    draw.mkdir()
    for asset, resource in [("garden","stage"), ("rose","rose")]:
        for i in range(8):
            with Image.open(w / f"assets/{asset}{i}.webp") as im:
                im.thumbnail((420,420))
                im.save(draw / f"{resource}{i}.webp", quality=80)
    with Image.open(root.parent / "assets/icon.png") as im:
        im.thumbnail((144,144))
        im.save(draw / "app_icon.png")
    (w / "gen").mkdir()
    (w / "classes").mkdir()
    run([tools/"aapt","package","-f","-M",root/"AndroidManifest.xml","-S",w/"res","-A",w/"assets","-I",android,"-J",w/"gen","-F",w/"base.apk"],check=True)
    run(["javac","-encoding","UTF-8","-source","8","-target","8","-classpath",android,"-d",w/"classes",*root.glob("src/*.java"),*(w/"gen").rglob("*.java")],check=True)
    run([tools/"d8","--min-api","26","--lib",android,"--output",w,*(w/"classes").rglob("*.class")],check=True)
    with zipfile.ZipFile(w/"base.apk","a",zipfile.ZIP_DEFLATED) as apk:
        apk.write(w/"classes.dex","classes.dex")
    run([tools/"zipalign","-f","4",w/"base.apk",w/"aligned.apk"],check=True)
    run([tools/"apksigner","sign","--ks",keys,"--ks-pass","pass:android","--out",out,w/"aligned.apk"],check=True)
    run([tools/"apksigner","verify",out],check=True)
print(out)
