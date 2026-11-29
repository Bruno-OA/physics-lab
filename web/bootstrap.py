"""Executa o módulo original e mantém suas referências vivas no navegador."""
import sys
import types
import matplotlib
import browser_backend


def start(source, filename, has_main, output):
    browser_backend.configure(output)
    matplotlib.use('module://browser_backend', force=True)
    import matplotlib.pyplot as plt
    plt.ioff()
    module = types.ModuleType('simulador_original')
    module.__file__ = filename
    sys.modules[module.__name__] = module
    exec(compile(source, filename, 'exec'), module.__dict__)
    # ADO 1 já executa no corpo do arquivo. Os outros expõem main().
    instance = module.main() if has_main else None
    plt.show()
    return module, instance
