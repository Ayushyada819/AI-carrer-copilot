import importlib.util

spec = importlib.util.spec_from_file_location("main_app", "Ai resume analyzer.py")
main_app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_app)
app = main_app.app
