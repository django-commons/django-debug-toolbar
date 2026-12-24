from django.http import HttpRequest, HttpResponseBadRequest, JsonResponse
from django.utils.html import escape
from django.utils.translation import gettext as _

from debug_toolbar._compat import login_not_required
from debug_toolbar.decorators import render_with_toolbar_language, require_show_toolbar
from debug_toolbar.panels import Panel
from debug_toolbar.toolbar import DebugToolbar, StoredDebugToolbar


@login_not_required
@require_show_toolbar
@render_with_toolbar_language
def render_panel(request: HttpRequest) -> HttpResponseBadRequest | JsonResponse:
    """Render the contents of a panel"""
    request_id = request.GET.get("request_id")
    panel_id = request.GET.get("panel_id")
    if not request_id or not panel_id:
        return HttpResponseBadRequest('"request_id" and "panel_id" are required')
    toolbar: StoredDebugToolbar | None = DebugToolbar.fetch(request_id, panel_id)
    panel: Panel | None = None
    if toolbar is not None:
        try:
            panel = toolbar.get_panel_by_id(panel_id)
        except KeyError:
            # The panel isn't in the stored toolbar, for example because it was
            # removed from DEBUG_TOOLBAR_PANELS after the request was stored.
            pass
    if panel is None:
        content = _(
            "Data for this panel isn't available anymore. "
            "Please reload the page and retry."
        )
        content = f"<p>{escape(content)}</p>"
        scripts = []
    else:
        content = panel.content
        scripts = panel.scripts
    return JsonResponse({"content": content, "scripts": scripts})
