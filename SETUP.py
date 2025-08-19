
from cx_Freeze import setup,Executable,sys
includefiles=['customer-service.ico']
excludes=[]
packages=[]
base=None
if sys.platform=="win32":
    base="Win32GUI"

shortcut_table=[
    ("DesktopShortcut",
     "DesktopFolder",
     "CSP CUSTOMER MANAGEMENT",
     "TARGETDIR",
     "[TARGETDIR]APP.exe",
     None,
     None,
     None,
     None,
     None,
     None,
     "TARGETDIR",
     )
]
msi_data={"Shortcut":shortcut_table}

bdist_msi_options={'data':msi_data}
setup(
    version="0.1",
    description="CSP CUSTOMER MANAGEMENT",
    author="ADITYA",
    name="CSP CUSTOMER MANAGEMENT",
    options={'build_exe':{'include_files':includefiles},'bdist_msi':bdist_msi_options,},
    executables=[
        Executable(
            script="App.py",
            base=base,
            icon='customer-service.ico',
        )
    ]
)
