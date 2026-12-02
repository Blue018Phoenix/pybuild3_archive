# Imports
import sys
import os

try:
    from packaging.version import Version
except ImportError as e:
    os.system("pip install packaging")
    from packaging.version import Version
try:
    from colorama import Fore, Back, Style
except ImportError as e:
    os.system("pip install colorama")
    from colorama import Fore, Back, Style
try:
    from PIL import Image
except ImportError as e:
    os.system("pip install Pillow")
    from PIL import Image
try:
    import icoutil
except ImportError as e:
    os.system("pip3 install icoutil")
    import icoutil


class Private:
    CLANG_MINVER = Version("19.1.0")
    CLANG_MAXVER = Version("21.2.0")

class Public:
    CXX_STD = "c++23"
    COMPILER = "clang++"

    #PLATFORM_LINKS = ["msvcrt", "libcmt","version","windows"]
    PLATFORM_LINKS = ["kernel32", "user32", "ole32", "oleaut32", "gdi32", "msvcrt", "libcmt", "advapi32", "ws2_32", "crypt32", "winmm", "Shell32", "winmm", "imm32", "setupapi", "version"]

    PLATFORM_INCLUDES = []
    PLATFORM_ARGS = "-target x86_64-pc-windows-msvc -Wl,-subsystem:windows"
    PLATFORM_DEFINES = ["PLATFORM=\"\"\"NTOS_WINDOWS\"\"\"", "PLATFORM_WINDOWS=1"]

def get_ext(key):
    d = {
        "Executable" : ".exe",
        "Library" : ".dll -shared",
        "Link" : ".lib -static"
    }
    return d[key]

def get_includes():
    return Public.PLATFORM_INCLUDES

def get_defines():
    return Public.PLATFORM_DEFINES

def get_links():
    return Public.PLATFORM_LINKS

def get_args():
    return Public.PLATFORM_ARGS

def get_compiler():
    return f"{Public.COMPILER} --std={Public.CXX_STD} "

def make_resfile(meta : dict, outdir, projectdir):
    iconpath = ""
    version0 = meta.get("VersionBlk",[0,0,0,0])[0]
    version1 = meta.get("VersionBlk",[0,0,0,0])[1]
    version2 = meta.get("VersionBlk",[0,0,0,0])[2]
    version3 = meta.get("VersionBlk",[0,0,0,0])[3]
    productname = meta.get("ProductName","")
    description = meta.get("Description","")
    cpyright = meta.get("Copyright","")
    developer = meta.get("Developer","")

    try:
        if meta.get("Icon","") != "" or meta.get("BigIcon","") != "":
            
            im16 = 0
            im20 = 0
            im24 = 0
            im32 = 0
            im40 = 0
            im64 = 0
            im96 = 0
            im128 = 0
            im256 = 0

            smim = 0
            lgim = 0

            if meta.get("Icon","") != "" and meta.get("BigIcon","") != "":
                smim = Image.open(f"{projectdir}/{meta.get('Icon','')}")
                smim.convert("RGBA")
                lgim = Image.open(f"{projectdir}/{meta.get('BigIcon','')}")
                lgim.convert("RGBA")
            elif meta.get("BigIcon","") != "" and meta.get("BigIcon","") == "":
                smim = Image.open(f"{projectdir}/{meta.get('Icon','')}")
                smim.convert("RGBA")
                lgim = Image.open(f"{projectdir}/{meta.get('Icon','')}")
                lgim.convert("RGBA")
            elif meta.get("BigIcon","") == "" and meta.get("BigIcon","") != "":
                smim = Image.open(f"{projectdir}/{meta.get('BigIcon','')}")
                smim.convert("RGBA")
                lgim = Image.open(f"{projectdir}/{meta.get('BigIcon','')}")
                lgim.convert("RGBA")

            im16 = smim.resize([16,16])
            im20 = smim.resize([20,20])
            im24 = smim.resize([24,24])
            im32 = smim.resize([32,32])
            im40 = smim.resize([40,40])
            im64 = smim.resize([64,64])
            
            im96 = smim.resize([96,96])

            im128 = lgim.resize([128,128])
            im256 = lgim.resize([256,256])

            images = [im16,im20,im24,im32,im40,im64,im96,im128,im256]
            sizes = [(16,16),(20,20),(24,24),(32,32),(40,40),(64,64),(96,96),(128,128),(256,256)]

            for i in range(0,9):
                images[i].save(
                    f"{outdir}/icon_{str(sizes[i][0])}.png",
                    format="PNG"
                )


            ico = icoutil.IcoFile()
            ico.add_png(f"{outdir}/icon_{str(sizes[0][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[1][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[2][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[3][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[4][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[5][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[6][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[7][0])}.png")
            ico.add_png(f"{outdir}/icon_{str(sizes[8][0])}.png")
            ico.write(f"{outdir}/icon.ico")
            iconpath = f"{outdir}/icon.ico"

    except:
        print(Fore.YELLOW + "Could not create icon resource." + Fore.RESET)

    f = open(f"{outdir}/resource.rc","w",encoding="utf-8")
    #f.write(f"IDI_ICON1	ICON	\"{iconpath}\"\n\n1 VERSIONINFO\nFILEVERSION {version0},{version1},{version2},{version3}\nPRODUCTVERSION  {version0},{version1},{version2},{version3}\nFILEOS 0x40004\nFILETYPE 0x1\n" + "{" + f"\nBLOCK \"StringFileInfo\"\n" + "{" + f"\nBLOCK \"000004B0\"\n" + "{" + f"\nVALUE \"CompanyName\", \"{developer}\"\nVALUE \"FileDescription\", \"{description}\"\nVALUE \"LegalCopyright\", \"{cpyright}\"\nVALUE \"ProductName\", \"{productname}\"\nVALUE \"FileVersion\", \"{version0}.{version1}{version2}\"\nVALUE \"ProductVersion\", \"{version0}.{version1}{version2}\"\n" + "}" + f"\n" + "}" + f"\nBLOCK \"VarFileInfo\"\n" + "{" + f"\nVALUE \"Translation\", 0x0000 0x04B0\n" + "}\n}\n\n")
    
    if iconpath != "":
        f.write(f"IDI_ICON1	ICON	\"{iconpath}\"\n\n")
    f.write(f"1 VERSIONINFO\nFILEVERSION {version0},{version1},{version2},{version3}\nPRODUCTVERSION  {version0},{version1},{version2},{version3}\nFILEOS 0x40004\nFILETYPE 0x1\n" + "{" + f"\nBLOCK \"StringFileInfo\"\n" + "{" + f"\nBLOCK \"000004B0\"\n" + "{" + f"\nVALUE \"CompanyName\", \"{developer}\"\nVALUE \"FileDescription\", \"{description}\"\nVALUE \"LegalCopyright\", \"{cpyright}\"\nVALUE \"ProductName\", \"{productname}\"\nVALUE \"FileVersion\", \"{version0}.{version1}{version2}\"\nVALUE \"ProductVersion\", \"{version0}.{version1}{version2}\"\n" + "}" + f"\n" + "}" + f"\nBLOCK \"VarFileInfo\"\n" + "{" + f"\nVALUE \"Translation\", 0x0000 0x04B0\n" + "}\n}\n\n")
    
    f.close()
    print(f"Wrote Metafile to {outdir}/resource.rc")
    os.system(f"llvm-rc {outdir}/resource.rc ")
    return True

def can_build():
    #os.environ.get()
    cmd = Public.COMPILER + " --version"
    print(Fore.MAGENTA)
    #os.system(f"{cmd} > {os.devnull}")
    result = os.popen(cmd + f" < {os.devnull}").read()

    try:
        cur_clangver = Version(result[14:20])
    except:
        print(Fore.RED + "Error! clang is invalid or llvm is not installed! Install LLVM!" + Fore.RESET)
        return 0

    check = 0 # Must be 2

    if cur_clangver >= Private.CLANG_MINVER and cur_clangver <= Private.CLANG_MAXVER:
        print(Fore.GREEN + "Clang Version is " + str(cur_clangver) + ", which is allowed!" + Fore.RESET)
        print("\t~ " + Fore.YELLOW + str(Private.CLANG_MINVER) + " - " + Fore.CYAN + str(cur_clangver) + Fore.YELLOW + " - " + str(Private.CLANG_MAXVER) + Fore.RESET)
        check += 1
    elif cur_clangver < Private.CLANG_MINVER:
        print(Fore.RED + "Clang Version is " + str(cur_clangver) + ", which is bellow minimum of " + str(Private.CLANG_MINVER) + "!" + Fore.RESET)
    elif cur_clangver > Private.CLANG_MAXVER:
        print(Fore.RED + "Clang Version is " + str(cur_clangver) + ", which is above maximum of " + str(Private.CLANG_MAXVER) + "!" + Fore.RESET)

    check += 1

    return check == 2