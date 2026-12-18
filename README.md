# Newspapers for AO3

Makes front pages and cut-out clippings for an AO3 chapter.

**To use it:** open the builder at https://manomarsqq.github.io/Newspapers-Ao3/, or open `index.html` in a browser. Nothing to install.

1. **Once per work:** copy the Work Skin. On AO3, go to Dashboard → Skins → My Work Skins → Create Work Skin, and paste it into the CSS box. Then pick it on the work's Edit page.
2. Pick a paper and a shape, and write it. **Load this paper's example** shows what each one can do.
3. Copy the newspaper and paste it into the chapter with the editor set to **HTML**.

A work can only use one Work Skin. If yours already has one, paste this CSS underneath it. Every class here starts with `np-`.

## What it makes

- **Papers:** Broadsheet, Tabloid, Old newsprint and Hometown weekly.
- **Shapes:** a front page, a clipping, or a clipping taped in. Any of them can have a handwritten note.
- **Pieces:** stories, pull quotes, notices, adverts and photos.

Headlines size themselves so they fit a phone. Stories fill a row from left to right. If one side runs short, set the next piece to **Under the one above**.

**Load one you already have** takes code from this page, or a clipping quoted in a chapter:

```
> **THE CHAMBERLAIN CLARION** · Friday, July 11, 1997 · Page 4
>
> **RECORD HEAT CRACKS GLASS ON CARLIN STREET**
>
> The story.
```

## Good to know

- AO3 can't store pictures. Upload photos to an image host and use the direct link, or use the printed stand-in, which needs no picture.
- AO3 can't load fonts. The automatic blackletter uses special characters instead, which screen readers stumble over. Pick **Classic serif** if that matters for your readers.

## Files

- `index.html`: the builder, with the skin copied inside it.
- `newspaper-work-skin.css`: the Work Skin. Edit this one, then run `py build.py` in this folder. It checks the CSS against AO3's rules and copies it into `index.html`.
