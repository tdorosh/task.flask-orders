from importlib import import_module


class BaseDomain:
    def __init__(self, obj):
        self.instance = obj

    @property
    def model(self):
        return self.instance.__class__


class DomainMixin:
    domain_class = ""

    @property
    def domain(self):
        if not hasattr(self, "_domain"):
            self._domain = self._get_domain_class()(self)
        return self._domain

    def _get_domain_class(self):
        if not self.domain_class:
            raise AttributeError("domain_class is not specified")

        module_path, class_name = self.domain_class.rsplit(".", 1)
        module = import_module(module_path)
        return getattr(module, class_name)
