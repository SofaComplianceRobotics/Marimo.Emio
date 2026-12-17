################# AI HEADER DISCLAIMER #################
# The majority of this file was generated using AI.
# Reviewed by : Eulalie Coevoet                    
########################################################

import marimo

__generated_with = "0.25.2"
app = marimo.App()

with app.setup:
    """
    This cell imports the required modules and sets the paths to your SOFA installation, assets, and scene. 
    Edit the paths below to match your setup.
    """
    import marimo as mo
    import subprocess
    from pathlib import Path
    import sys
    import os
    import inspect
    from collections.abc import Sequence

    # Edit these paths to match your setup. 
    PATH_TO_EMIO_LABS = Path(r'C:\Users\hanae\Downloads\emio-labs-main-unstable_windows_amd64')  # Windows: Path(r"C:\Users\YOU\AppData\Local\Programs\emio-labs")
    SOFA_ROOT = PATH_TO_EMIO_LABS / "resources" / "sofa"


@app.function(hide_code=True)
def sofa_env(os, sys, sofa_root: Path, assets: str | list[str]) -> dict:
    """
    Returns the environment variables required to run SOFA with the given SOFA_ROOT and assets paths.
    """ 
    env = os.environ.copy()
    sep = os.pathsep
    bin_dir = sofa_root / "bin"
    sofapython3 = sofa_root / "plugins" / "SofaPython3" / "lib" / "python3" / "site-packages"
    py_home = bin_dir / "python"
    env['SOFA_PYTHON_USE_ENVIRONMENT']="1"
    env["SOFA_ROOT"] = str(sofa_root)
    env["PATH"] = sep.join([env.get("PATH", ""), str(bin_dir)]) # makes the `runSofa` executable foundable by the subprocess

    if sys.platform.startswith("linux"):
        env["PYTHONHOME"] = str(py_home)
        env["LD_LIBRARY_PATH"] = sep.join([str(sofa_root / "lib"), str(py_home / "lib")])
        pythonpath = [py_home / "lib" / "python3.10" / "site-packages", sofapython3]
    elif sys.platform == "win32":
        env["PYTHONHOME"] = str(py_home)
        env["LD_LIBRARY_PATH"] = sep.join([str(sofa_root / "lib"), str(py_home / "Lib")])
        pythonpath = [py_home / "Lib" / "site-packages", sofapython3]
    else:  # macOS
        env["LD_LIBRARY_PATH"] = str(sofa_root / "lib")
        pythonpath = [sofapython3]

    if type(assets) is list:
        pythonpath.extend(path for path in assets if isinstance(path, str))
    elif type(assets) is str:
        pythonpath.append(assets)  # makes the `emio` package and assets importable
    else:
        print(f"The given extra Python paths are not of type list or str")
    env["PYTHONPATH"] = sep.join(str(p) for p in pythonpath)
    return env


@app.function(hide_code=True)
def sofa_command(sys, sofa_root: Path, scene: Path, scene_args=()) -> list:
    """
    Returns the command to run SOFA with the given SOFA_ROOT and scene path.
    """
    exe = sofa_root / "bin" / ("runSofa.exe" if sys.platform == "win32" else "runSofa")
    cmd = [str(exe), "-l", "SofaPython3,SofaImGui", "-g", "imgui", str(scene)]
    if scene_args:
        cmd += ["--argv", *scene_args]
    return cmd


@app.function(hide_code=True)
def launch_sofa(scene, extra_pythonpaths: str | list[str]):
    print(f"Running sofa scene {scene} with:\n- SOFA_ROOT={SOFA_ROOT}\n- Extra Pythonpaths={extra_pythonpaths}")
    env = sofa_env(os, sys, SOFA_ROOT, extra_pythonpaths)    
    return subprocess.Popen(
        sofa_command(sys, SOFA_ROOT, scene),
        env=env,
        cwd=scene.parent,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )


@app.function(hide_code=True)
def run_sofa_button(scene: list | str, assets=""):
    """
    Returns a Run SOFA button that launches the given SOFA Robotics simulation when clicked with the given folders in the PYTHONPATH variable.

    Parameters:
  - `scene`: can be a string to the SOFA scene or a list of FileInfo (result of marimo's `file_browser`)
  - `assets`: a list of paths to add to the PYTHONPATH environment variable
    """

    # Scene sanitizing
    scene_invalid = False
    if not scene:
        mo.md(f"Error: Scene is missing. Please provide it to launch SOFA.")
        scene_invalid = True
        
    if scene and type(scene) is not str:
        if hasattr(scene[0], "path"):
            scene = scene[0].path
            

    # Assets sanitizing
    if isinstance(assets, Sequence):
        sanitized_assets=[]
        for asset in assets:
            if hasattr(asset, "path"):
                sanitized_assets.append(str(asset.path))
            else:
                sanitized_assets.append(str(asset))
            assets = sanitized_assets
    btn = mo.ui.button(
        label="Run SOFA",
        on_click=lambda _: launch_sofa(scene, assets),
        disabled=scene_invalid,
        tooltip="Launches "+str(scene)    
    )

    if scene_invalid:
        error_msg = mo.md(
            "**Error:** Scene is missing. Please provide it to launch SOFA."
        ).callout(kind="danger")
        return mo.vstack([btn, error_msg])
        
    return btn


@app.cell(hide_code=True)
def _():
    mo.md("""
    # Create a "Run SOFA" button in a Marimo notebook

    Include the content of the file `run_sofa_button.py` (above this cell) in your marimo notebook to be able to
    add a **Run SOFA** button that launches the digital twin of Emio in SOFA Robotics, like it is done in the Emio Labs application. The button is created with the `run_sofa_button` function call.
    """)
    return


@app.cell(hide_code=True)
def _():
    mo.image("emio-labs.png", alt="Emio Labs application screenshot", width="25%", caption="Emio Labs application screenshot", rounded=True)
    return


@app.cell(hide_code=True)
def _():

    doc = inspect.cleandoc(run_sofa_button.__doc__ or "")

    mo.md(f"""
    To add a runSofa button to your marimo notebook use the following: 

    `run_sofa_button(scene: list[Path] | str, assets="")`

    {doc}
    """)
    return


@app.cell(hide_code=True)
def _():
    SCENE = mo.ui.file_browser(initial_path=Path.home(), multiple=False, label='Scene file to launch', selection_mode="file", filter=r'.*\.py$')
    SCENE
    return (SCENE,)


@app.cell(hide_code=True)
def _():
    ASSETS = mo.ui.file_browser(initial_path=Path.home(), multiple=True, label='Extra Python directories', selection_mode="directory")
    ASSETS
    return (ASSETS,)


@app.cell
def _(ASSETS, SCENE):
    """
    This cell displays the Run SOFA button in the notebook, and displays the process log of the SOFA simulation when the button is clicked.
    """
    run_sofa_button(SCENE.value, ASSETS.value)
    return


if __name__ == "__main__":
    app.run()
