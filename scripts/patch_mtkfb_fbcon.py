#!/usr/bin/env python3
"""Patch MT6765 mtkfb.c for native Linux fbcon support (colors, auto-flush, cursor)."""
import sys

path = sys.argv[1]
with open(path, "r") as f:
    src = f.read()

orig = src

# 1. Fix missing <linux/console.h>
if "<linux/console.h>" not in src:
    src = "#include <linux/console.h>\n" + src

# 2. Fix ABGR8888 byte order in mtkfb_setcolreg (red.offset=0, blue.offset=16)
old_col = """\t\t((u32 *) (info->pseudo_palette))[regno] =
\t\t    (0xff000000) |
\t\t    ((red & 0xFF00) << 8) | ((green & 0xFF00)) |
\t\t    ((blue & 0xFF00) >> 8);"""
new_col = """\t\t((u32 *) (info->pseudo_palette))[regno] =
\t\t    (0xff000000) |
\t\t    ((blue & 0xFF00) << 8) | ((green & 0xFF00)) |
\t\t    ((red & 0xFF00) >> 8);"""
assert old_col in src, "mtkfb_setcolreg 32-bit block not found"
src = src.replace(old_col, new_col, 1)

# 3. Forward declarations before set_fb_fix()
fwd_anchor = "static void set_fb_fix(struct mtkfb_device *fbdev)"
assert fwd_anchor in src, "set_fb_fix anchor not found"
if "static void mtkfb_fillrect(" not in src:
    src = src.replace(
        fwd_anchor,
        "static void mtkfb_fillrect(struct fb_info *info, const struct fb_fillrect *rect);\n"
        "static void mtkfb_copyarea(struct fb_info *info, const struct fb_copyarea *area);\n"
        "static void mtkfb_imageblit(struct fb_info *info, const struct fb_image *image);\n\n"
        + fwd_anchor,
        1,
    )

# 4. Add thin fbcon flush wrappers right before mtkfb_ops (after mtkfb_pan_display_impl)
helper = """
static void mtkfb_fbcon_flush(struct fb_info *info)
{
\tif (!info || in_atomic() || irqs_disabled())
\t\treturn;
\tmtkfb_pan_display_impl(&info->var, info);
}

static void mtkfb_fillrect(struct fb_info *info, const struct fb_fillrect *rect)
{
\tcfb_fillrect(info, rect);
\tmtkfb_fbcon_flush(info);
}

static void mtkfb_copyarea(struct fb_info *info, const struct fb_copyarea *area)
{
\tcfb_copyarea(info, area);
\tmtkfb_fbcon_flush(info);
}

static void mtkfb_imageblit(struct fb_info *info, const struct fb_image *image)
{
\tcfb_imageblit(info, image);
\tmtkfb_fbcon_flush(info);
}

static struct fb_ops mtkfb_ops = {"""

anchor = "static struct fb_ops mtkfb_ops = {"
assert anchor in src, "mtkfb_ops anchor not found"
if "mtkfb_fbcon_flush" not in src:
    src = src.replace(anchor, helper, 1)

# 5. Hook wrappers in mtkfb_ops and set_fb_fix
for fn in ("fillrect", "copyarea", "imageblit"):
    src = src.replace(f"\t.fb_{fn} = cfb_{fn},", f"\t.fb_{fn} = mtkfb_{fn},")
    src = src.replace(f"\tfbops->fb_{fn} = cfb_{fn};", f"\tfbops->fb_{fn} = mtkfb_{fn};")

# 6. Disable no-op mtkfb_soft_cursor so fbcon draws cursor via soft_cursor/fb_imageblit
src = src.replace("\t.fb_cursor = mtkfb_soft_cursor,", "\t.fb_cursor = NULL,")
src = src.replace("static int mtkfb_soft_cursor(", "static int __maybe_unused mtkfb_soft_cursor(")

assert src != orig, "No changes applied!"
with open(path, "w") as f:
    f.write(src)
print(f"Patched {path} successfully ({len(src)} bytes)")
