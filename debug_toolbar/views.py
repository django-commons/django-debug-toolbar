from django.http import HttpRequest, JsonResponse
from django.utils.html import escape
from django.utils.translation import gettext as _

from debug_toolbar._compat import login_not_required
from debug_toolbar.decorators import render_with_toolbar_language, require_show_toolbar
from debug_toolbar.panels import Panel
from debug_toolbar.toolbar import DebugToolbar, StoredDebugToolbar


def _get_stored_panel(request_id: str, panel_id: str) -> Panel | None:
    toolbar: StoredDebugToolbar | None = DebugToolbar.fetch(request_id, panel_id)
    if toolbar is None:
        return None
    try:
        return toolbar.get_panel_by_id(panel_id)
    except KeyError:
        # The panel may have been removed from DEBUG_TOOLBAR_PANELS after the
        # request was stored.
        return None


@login_not_required
@require_show_toolbar
@render_with_toolbar_language
def render_panel(request: HttpRequest) -> JsonResponse:
    """Render the contents of a panel"""
    panel = _get_stored_panel(request.GET["request_id"], request.GET["panel_id"])
    if panel is not None:
        return JsonResponse({"content": panel.content, "scripts": panel.scripts})

    message = _(
        "Data for this panel isn't available anymore. Please reload the page and retry."
    )
    return JsonResponse({"content": f"<p>{escape(message)}</p>", "scripts": []})
