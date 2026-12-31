import functools
from contextvars import ContextVar

from django.template.backends.jinja2 import Template as JinjaTemplate
from django.template.context import make_context
from django.test.signals import template_rendered
from jinja2 import Environment

_rendering = ContextVar("djdt_jinja_rendering", default=None)


def _instrument_template(template):
    """Instrument actual rendering, not template lookups (which can be cache hits)."""
    original = template.root_render_func
    if getattr(original, "_djdt_instrumented", False):
        return

    def send_signal(context):
        rendering = _rendering.get()
        if rendering is None:
            return
        backend, request, root_template = rendering
        if backend.env is not template.environment or template is root_template:
            return
        django_template = JinjaTemplate(template, backend)
        django_template.name = template.name
        template_rendered.send(
            sender=django_template,
            template=django_template,
            context=make_context(dict(context.get_all()), request),
        )

    if template.environment.is_async:

        @functools.wraps(original)
        async def wrapped(context):
            send_signal(context)
            async for item in original(context):
                yield item

    else:

        @functools.wraps(original)
        def wrapped(context):
            send_signal(context)
            yield from original(context)

    wrapped._djdt_instrumented = True
    template.root_render_func = wrapped


def patch_jinja_render():
    if getattr(JinjaTemplate.render, "_djdt_instrumented", False):
        return

    orig_render = JinjaTemplate.render
    orig_load = Environment._load_template

    @functools.wraps(orig_load)
    def wrapped_load(self, name, globals):
        template = orig_load(self, name, globals)
        rendering = _rendering.get()
        if rendering is not None and rendering[0].env is self:
            _instrument_template(template)
        return template

    @functools.wraps(orig_render)
    def wrapped_render(self, context=None, request=None):
        # A parent or included template executes its root render function
        # directly rather than calling Django's backend render method.
        self.name = self.template.name
        template_rendered.send(
            sender=self, template=self, context=make_context(context, request)
        )
        token = _rendering.set((self.backend, request, self.template))
        try:
            return orig_render(self, context, request)
        finally:
            _rendering.reset(token)

    wrapped_render._djdt_instrumented = True
    JinjaTemplate.original_render = orig_render
    JinjaTemplate.render = wrapped_render
    Environment._load_template = wrapped_load
