"""Рамки распознанных объектов поверх картинки (общие для панели и отдельного окна)."""
from interface.theme import AMBER, CYAN, FONT, GREEN

BOX_COLORS = (CYAN, GREEN, AMBER, "#ff7ad9", "#b48cff", "#ffffff")


def draw_boxes(c, boxes, iw, ih, cw, ch, tag="det"):
    """iw x ih — размер картинки на canvas (по центру), cw x ch — размер самого canvas."""
    c.delete(tag)
    ox, oy = (cw - iw) / 2, (ch - ih) / 2
    for i, d in enumerate(boxes):
        col = BOX_COLORS[i % len(BOX_COLORS)]
        x1, y1 = ox + d.x * iw, oy + d.y * ih
        x2, y2 = x1 + d.w * iw, y1 + d.h * ih
        c.create_rectangle(x1, y1, x2, y2, outline=col, width=2, tags=tag)
        ty = y1 - 14 if y1 > oy + 14 else y1 + 1
        t = c.create_text(x1 + 3, ty, text="%s %d%%" % (d.label, round(d.score * 100)),
                          anchor="nw", fill=col, font=(FONT, 8, "bold"), tags=tag)
        bb = c.bbox(t)
        if bb:
            bg = c.create_rectangle(bb, fill="#000000", outline="", tags=tag)
            c.tag_lower(bg, t)
