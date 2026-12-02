# Imports
import sys
import os
import importlib
import json
import shutil
import subprocess
try:
    import shutil
except ImportError as e:
    os.system("pip install shutil")
try:
    from checksumdir import dirhash
except ImportError as e:
    os.system("pip install checksumdir")
try:
    from colorama import Fore, Back, Style
except ImportError as e:
    os.system("pip install colorama")
try:
    from packaging.version import Version
except ImportError as e:
    os.system("pip install packaging")
    from packaging.version import Version

ROOTDIR = ""
PROJECTDIR = ""

class Global:

    Platform = "" # Must be set
    Configuration = "debug" # Development (No Optimization, Debug, Symbols), Debug (Partial Optization, Debug, No Symbols), Release (Full Optimization, No Debug, No Symbols)

    Defines = []
    Links = []
    Includes = []

    LinkDirs = []

    Objects = []

class PyBuild: # Basic class for pybuild specific aspects
    version = Version("1011")

    def pth(string): # Stupid macro function to fix windows bullshit, for somereason windows uses \ for paths, and sometimes \\ inconsistantly, this is stupid and makes things look ugly, but also screws over stuff on linux.

        r = ""
        l = ""
        for char in string:
            if(char == "\\"):
                r = r + "/"
            else:
                r = r + char

            l = char
        
        l = ""
        k = ""

        for char in r:
            if(char == l and char == "/"):
                k = k
            else:
                k = k + char
            l = char
        
        r = k

        return r

    def fp(string): # Stupid macro function to fix windows bullshit, for somereason windows uses \ for paths, and sometimes \\ inconsistantly, this is stupid and makes things look ugly, but also screws over stuff on linux.

        r = ""
        l = ""
        for char in string:
            if(char == "\\"):
                r = r + "/"
            else:
                r = r + char

            l = char
        
        l = ""
        k = ""

        for char in r:
            if(char == l and char == "/"):
                k = k
            else:
                k = k + char
            l = char
        
        r = k

        return r

    def eff(non_f_str: str):
        global PROJECTDIR
        global ROOTDIR
        r = eval(f'f"""{non_f_str}"""')
        return PyBuild.fp(r)
        

    def err(out):
        print(Fore.RED + out + Fore.RESET)
        exit(-1) # -1 indicates failure

    def arg(val):
        for arg in sys.argv:
            if len(arg.split("=")) == 2 and arg.split("=")[0] == val:
                return arg.split("=")[1]
        return -1 # Default value, if received treat as the param not being specified

    def parse(path : str, select): # Parses the target file
        global PROJECTDIR
        PROJECTDIR = path + "\\..\\"
        tmpselect = select
        if select == -1:
            tmpselect = "(whatevers defined as the first subtarget)"
        print(f"\n{Fore.WHITE}{path}{Fore.LIGHTYELLOW_EX} select {Fore.WHITE}{tmpselect}{Fore.RESET}\n")

        PbyFile = None
        try:
            with open(path, 'r', encoding='utf-8') as file:
                PbyFile = json.load(file)
        except Exception as e:
            PyBuild.err(f"\nCould not find the specified target file, exiting...\n{e}")
        
        if select == -1:
            # Use the first listed target
            PbyFile = next(iter(PbyFile.items()))[select]
        else:
            try:
                PbyFile[select]
            except:
                PyBuild.err("\nInvalid SubTarget, exiting...")
            PbyFile = PbyFile[select]

        print(f"{Fore.LIGHTBLACK_EX}{PbyFile}{Fore.RESET}\n")

        # Run basic checks if we can build
        try:
            if "Skip" in PbyFile and PbyFile["Skip"] == True:
                print(f"{Fore.LIGHTYELLOW_EX}This project/module is marked to be skipped, so we are skipping it...{Fore.RESET}\n")
                return
            if "all" not in PbyFile["SupportedPlatforms"] and Global.Platform not in PbyFile["SupportedPlatforms"]:
                print(f"{Fore.LIGHTYELLOW_EX}This project/module does not support the target platform, so we are skipping it...{Fore.RESET}\n")
                return
            if Global.Configuration not in PbyFile["SupportedConfigurations"]:
                print(f"{Fore.LIGHTYELLOW_EX}This project/module does not support the target configuration, so we are skipping it...{Fore.RESET}\n")
                return

            # Commence
            if PbyFile["Module"]: # Treat modules differently
                # First try to see if this is even a valid pbytarget file (for modules)
                try:
                    PbyFile["SourceDir"] == ""
                    PbyFile["OutDir"] == ""
                    PbyFile["OutName"] == ""
                    PbyFile["CoreHeader"] == ""
                    #PbyFile["IncludeMeDir"] == ""
                    if "Critical" in PbyFile:
                        PbyFile["Critical"] == True
                except Exception as e:
                    PyBuild.err(f"The currently parsed pbytarget is invalid! Exiting! (0)\n{e}")
            else:
                # First try to see if this is even a valid pbytarget file
                try:
                    PbyFile["Type"] == ""
                    PbyFile["SourceDir"] == ""
                    PbyFile["OutDir"] == ""
                    PbyFile["OutName"] == ""
                    if "Critical" in PbyFile:
                        PbyFile["Critical"] == True
                except:
                    PyBuild.err("The currently parsed pbytarget is invalid! Exiting! (1)")
                
                if PbyFile["Type"] == "Executable": # Runable Binary
                    pass
                elif PbyFile["Type"] == "Library": # Static Library
                    pass
                elif PbyFile["Type"] == "External": # Dynamic Library
                    pass
                else: # Fail condition
                    PyBuild.err("The currently parsed pbytarget is invalid! Exiting! (2)")
        except:
            PyBuild.err("The currently parsed pbytarget is invalid! Exiting! (3)")
        
        # Yknow what we'll leve the previous block as a checker block rather than doing any parsing there
        # Lets do parsing after here instead

        # Create needed folders
        if not os.path.isdir(f"{path}/../.obj/{PyBuild.arg('platform')}/"):
            os.makedirs(f"{path}/../.obj/{PyBuild.arg('platform')}/")
        if not os.path.isdir(f"{PyBuild.eff(PbyFile['OutDir'])}"):
            os.makedirs(f"{PyBuild.eff(PbyFile['OutDir'])}")

        for entry in PbyFile["LinkDirs"]:
            Global.LinkDirs.append(entry)
        for entry in PbyFile["Links"]:
            Global.Links.append(entry)
        for entry in PbyFile["Includes"]:
            Global.Includes.append(entry)
        for entry in PbyFile["Defines"]:
            Global.Defines.append(entry)

        for entry in Platform.get_links():
            Global.Links.append(entry)
        for entry in Platform.get_includes():
            Global.Includes.append(entry)
        for entry in Platform.get_defines():
            Global.Defines.append(entry)

        if not PbyFile["Module"]: # Project Parse
            Global.Defines.append(f"PROJECT_{PbyFile['OutName']}")

            if "Metadata" in PbyFile:
                Platform.make_resfile(PbyFile["Metadata"],f"{path}/../.obj/{PyBuild.arg('platform')}/",PROJECTDIR)

            # Parse all modules first
            if "Modules" in PbyFile:
                for module in PbyFile["Modules"]:
                    if module.count == 2:
                        PyBuild.parse(f"{PyBuild.eff(module[0])}",module[1])
                    else:
                        PyBuild.parse(f"{PyBuild.eff(module[0])}",-1)

            try:
                if PyBuild.build(PbyFile,path) == 1:
                    PyBuild.err("The main project failed to build... We have to exit!")
            except Exception as e:
                PyBuild.err(f"A fatal error happened while compiling! Exiting... (0)\n{e}")


        else: # Module Parse

            # Parse all (sub)modules first
            if "Modules" in PbyFile:
                Global.Defines.append(f"MODULE_{PbyFile['OutName']}")

                for module in PbyFile["Modules"]:
                    if module.count == 2:
                        PyBuild.parse(f"{PyBuild.eff(module[0])}",module[1])
                    else:
                        PyBuild.parse(f"{PyBuild.eff(module[0])}",-1)
                PROJECTDIR = path + "\\..\\"
                if "Links" in PbyFile:
                    for link in PbyFile["Links"]:
                            Global.Links.append(link)
                if "LinkDirs" in PbyFile:
                    for link in PbyFile["LinkDirs"]:
                            Global.LinkDirs.append(f"{PyBuild.eff(link)}")

                if os.path.exists(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash") and dirhash(f"{PyBuild.eff(PbyFile['SourceDir'])}","md5") == open(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash", 'r', encoding='utf-8').readline():
                    print(f"\n{Fore.LIGHTYELLOW_EX}Module has no changes, build skipped...{Fore.RESET}\n")
                    if "IncludeMeDir" in PbyFile:
                        Global.Includes.append(f"{PyBuild.eff(PbyFile['IncludeMeDir'])}/")
                    for root, dirs, files in os.walk(f"{path}/../.obj/{PyBuild.arg('platform')}/"):
                        for file in files:
                            if file.find(".obj") == -1 and file.find(".res") == -1:
                                pass
                            elif not file.find(f".{Global.Platform}") == -1:
                                print(file)
                                Global.Objects.append(os.path.join(root, file))
                    return
                else:
                    print(f"\n{Fore.LIGHTYELLOW_EX}Module scheduled for build...{Fore.RESET}\n")
                    open(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash", 'w', encoding='utf-8').write(dirhash(f"{PyBuild.eff(PbyFile['SourceDir'])}","md5"))
            
            try:
                if PyBuild.build(PbyFile,path) == 1:
                    if os.path.exists(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash"):
                        os.remove(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash")
                        if not PbyFile["Module"] or ("Critical" in PbyFile and PbyFile["Critical"]):
                            PyBuild.err(f"Module \"{PbyFile['OutName']}\" failed to build... It's also marked as critical so we need to exit!\n")
            except Exception as e:
                if os.path.exists(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash"):
                    os.remove(f"{path}/../.{Global.Platform}.{PbyFile['OutName']}.dhash")
                PyBuild.err(f"A fatal error happened while compiling! Exiting... (1)\n{e}")

    def build(pfile,workingpath): # 0 indicates no issues, 1 indicates a fail
        global PROJECTDIR
        global ROOTDIR
        PROJECTDIR = workingpath + "\\..\\"

        ret = 1
    
        if pfile["Module"]:
            #links = ""
            #linkdirs = ""
            includes = ""
            defines = ""

            """
            for e in Global.Links:
                links += f"-l{e} "
            if "Links" in pfile:
                for link in pfile["Links"]:
                    links += f"-l{e} "

            for e in Global.LinkDirs:
                linkdirs += f"-L{e} "
            if "LinkDirs" in pfile:
                for e in pfile["LinkDirs"]:
                    links += f"-L{e} "
            """

            """
            if "Links" in pfile:
                for link in pfile["Links"]:
                        Global.Links.append(link)
            if "LinkDirs" in pfile:
                for link in pfile["LinkDirs"]:
                        Global.LinkDirs.append(f"-L{workingpath}/../{link}")
                        print(Global.LinkDirs)
            """

            for e in Global.Includes:
                includes += f"-I{PyBuild.eff(e)} "
            if "Includes" in pfile:
                for e in pfile["Includes"]:
                    includes += f"-I{PyBuild.eff(e)} "
            
            for e in Global.Defines:
                defines += f"-D{e} "
            if "Defines" in pfile:
                for e in pfile["Defines"]:
                    defines += f"-D{e} "

            #defines += f"MODULE_{pfile['OutName']}=1"

            i = 0
            for root, dirs, files in os.walk(f"{PyBuild.pth(PyBuild.eff(pfile['SourceDir']))}"):
                for file in files:
                    print(file)
                    if file.find(".cpp") == -1 or file.find(".c") == -1:
                        pass
                    else:
                        print(f"{Fore.LIGHTMAGENTA_EX}Compile Module.{str(i)}.{pfile['OutName']}.obj ({os.path.join(root, file)}){Fore.RESET}")

                        dflags = ""
                        if Global.Configuration == "debug":
                            dflags = "-O1 -g"
                        elif Global.Configuration == "development":
                            dflags = "-O0 -g"
                        elif Global.Configuration == "release":
                            dflags = "-O2"

                        # Actually compile to obj

                        cmd = f"{Platform.get_compiler()} {dflags} -c {os.path.join(root, file)} {includes} {defines} -o {workingpath}/../.obj/{PyBuild.arg('platform')}/Module.{str(i)}.{pfile['OutName']}.{Global.Platform}.obj"
                        print(Fore.LIGHTBLUE_EX + "\n")
                        result = subprocess.run(cmd,capture_output=True,text=True)
                        print(Fore.RESET)
                        print(f"{Fore.RED}{result.stderr}{Fore.RESET}")
                        if not result.stdout.find("error") == -1 or result.returncode != 0:
                            print(f"{Fore.RED}We failed to build this module!{Fore.RESET}")
                            return 1
                        else:
                            Global.Objects.append(f"{workingpath}/../.obj/{PyBuild.arg('platform')}/Module.{str(i)}.{pfile['OutName']}.{Global.Platform}.obj")
                        
                        i += 1
            
            # To finish off, lets output the include header
            if not os.path.exists(f"{PyBuild.eff(pfile['OutDir'])}/{pfile['OutName']}"):
                os.symlink(f"{PyBuild.eff(pfile['CoreHeader'])}",f"{PyBuild.eff(pfile['OutDir'])}/{pfile['OutName']}")
            #shutil.copy(f"{PyBuild.eff(pfile['CoreHeader'])}",f"{PyBuild.eff(pfile['OutDir'])}/{pfile['OutName']}")
            if "IncludeMeDir" in pfile:
                Global.Includes.append(f"{PyBuild.eff(pfile['IncludeMeDir'])}/")

            ret = 0
        else:
            links = ""
            linkdirs = ""
            includes = ""
            defines = ""

            for e in Global.Links:
                links += f"-l{e} "
            if "Links" in pfile:
                for link in pfile["Links"]:
                    links += f"-l{e} "

            for e in Global.LinkDirs:
                linkdirs += f"-L{PyBuild.pth(PyBuild.eff(e))} "
            if "LinkDirs" in pfile:
                for e in pfile["LinkDirs"]:
                    linkdirs += f"-L{PyBuild.pth(PyBuild.eff(e))} "

            for e in Global.Includes:
                includes += f"-I{PyBuild.pth(PyBuild.eff(e))} "
            if "Includes" in pfile:
                for e in pfile["Includes"]:
                    includes += f"-I{PyBuild.pth(PyBuild.eff(e))} "
            
            for e in Global.Defines:
                defines += f"-D{e} "
            if "Defines" in pfile:
                for e in pfile["Defines"]:
                    defines += f"-D{e} "

            #defines += f"MODULE_{pfile['OutName']}=1"
            i = 0
            for root, dirs, files in os.walk(f"{workingpath}/../.obj/{PyBuild.arg('platform')}/"):
                for file in files:
                    if not file.find(".res") == -1:
                        Global.Objects.append(os.path.join(root, file))
                    elif not file.find(".ico") == -1:
                        pass
                    elif file.find(".obj") == -1 or file.find(".rc") == -1:
                        os.remove(f"{os.path.join(root, file)}")
            for root, dirs, files in os.walk(f"{PyBuild.pth(PyBuild.eff(pfile['SourceDir']))}"):
                for file in files:
                    if file.find(".cpp") == -1 or file.find(".c") == -1:
                        pass
                    #elif not file.find(".rc") == -1:
                        #Global.Objects.append(os.path.join(root, file))
                    else:
                        print(f"{Fore.LIGHTMAGENTA_EX}Compile Project.{str(i)}.{pfile['OutName']}.obj ({os.path.join(root, file)}){Fore.RESET}")

                        dflags = ""
                        if Global.Configuration == "debug":
                            dflags = "-O1 -g"
                        elif Global.Configuration == "development":
                            dflags = "-O0 -g"
                        elif Global.Configuration == "release":
                            dflags = "-O3"

                        # Actually compile to obj

                        cmd = f"{Platform.get_compiler()} {dflags} -c {os.path.join(root, file)} {includes} {defines} -o {workingpath}/../.obj/{PyBuild.arg('platform')}/Project.{str(i)}.{pfile['OutName']}.{Global.Platform}.obj"
                        print(Fore.LIGHTBLUE_EX + "\n")
                        #os.system(f"{cmd} > {os.devnull}")
                        result = subprocess.run(cmd,capture_output=True,text=True)
                        print(Fore.RESET)
                        print(result.stdout)
                        print(f"{Fore.RED}{result.stderr}{Fore.RESET}")
                        if result.stdout.find("error") == -1 and result.returncode == 0:
                            ret = 0
                        else:
                            ret = 1
                        Global.Objects.append(f"{workingpath}/../.obj/{PyBuild.arg('platform')}/Project.{str(i)}.{pfile['OutName']}.{Global.Platform}.obj")
                        i += 1

            # Assemble

            dflags = ""
            if Global.Configuration == "debug":
                dflags = "-O1 -g -DDEBUG"
            elif Global.Configuration == "development":
                dflags = "-O0 -g -DDEVELOPMENT"
            elif Global.Configuration == "release":
                dflags = "-O3 -DRELEASE"


            bstr = ""
            links = ""
            linkdirs = ""

            for e in Global.Links:
                links += f"-l{e} "
            for e in Global.LinkDirs:
                if not e == "":
                    linkdirs += f"-L{PyBuild.pth(PyBuild.eff(e))} "
            for obj in Global.Objects:
                bstr += f"{obj} "

            print(Global.Objects)

            toutdir = pfile['OutDir']
            if PyBuild.arg("outdir") != -1:
                toutdir = PyBuild.eff(PyBuild.arg("outdir"))
            cmd = f"{Platform.get_compiler()} {dflags} {bstr} {Platform.get_args()} {linkdirs} {links} -o {PyBuild.eff(toutdir)}/{pfile['OutName']}{Platform.get_ext(pfile['Type'])} -v"
            print(cmd)
            print(Fore.LIGHTBLUE_EX + "\n")
            #result = os.popen(cmd + f" < {os.devnull}").read()
            result = subprocess.run(cmd,capture_output=True,text=True)
            print(result.stdout)
            if result.stdout.find("error") == -1 and result.returncode == 0:
                print(f"{result.stderr}{Fore.RESET}")
                ret = 0
            else:
                print(f"{Fore.RED}{result.stderr}{Fore.RESET}")
                ret = 1

        return ret


print(f"{Fore.CYAN}PyBuild3 Version R{PyBuild.version}\n")

Platform = None # Platform handle
if PyBuild.arg("platform") == -1:
    PyBuild.err("No platform specified!")
else:
    try:
        Platform = importlib.import_module("platforms." + PyBuild.arg("platform"))
        Global.Platform = PyBuild.arg("platform")
    except:
        PyBuild.err("Invalid Platform specified, exiting...")

if PyBuild.arg("configuration") != -1:
    if PyBuild.arg("configuration") == "debug" or PyBuild.arg("configuration") == "development" or PyBuild.arg("configuration") == "release":
        Global.Configuration = PyBuild.arg("configuration")
    else:
        PyBuild.err("Invalid Configuration specified, exiting...")
else:
    Global.Configuration = "debug"
    print(f"{Fore.LIGHTBLACK_EX}No Configuration specified, defaulting to \"debug\".{Fore.RESET}")

if not Platform.can_build(): # Check if we can build.
    PyBuild.err("Platform.can_build() returned with false for platform " + PyBuild.arg("platform") +", exiting...")
Global.Defines.append(f"{Global.Configuration}=1")
if PyBuild.arg("target") == -1:
    print(f"\n{Fore.LIGHTYELLOW_EX}To build a project, use the target=%PATH_TO_TARGET% argument. (We are checking for a .pbytarget file)\nTo specify a sub project, use the subtarget argument.{Fore.RESET}")
    exit(0)
else:
    ROOTDIR = PyBuild.arg("target") + "\\..\\"
    PROJECTDIR = ROOTDIR
    PyBuild.parse(PyBuild.arg("target"),PyBuild.arg("subtarget"))
    
    print(f"\n{Fore.GREEN}Build Successful!{Fore.RESET}\n")
    
    """
    PbyFile = None
    try:
        with open(PyBuild.arg("target"), 'r', encoding='utf-8') as file:
            PbyFile = json.load(file)
    except:
        PyBuild.err("\nCould not find the specified target file, exiting...")

    if PyBuild.arg("subtarget") == -1:
        # Use the first listed target
        print("\n")
        PyBuild.parse(PbyFile,list(PbyFile.keys())[0])
    else:
        try:
            PbyFile[PyBuild.arg("subtarget")]
        except:
            PyBuild.err("\nInvalid SubTarget, exiting...")
        PyBuild.parse(PbyFile,PyBuild.arg("subtarget"))
    """