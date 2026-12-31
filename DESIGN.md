# Lab Bench

Keep the existing navigation and content hierarchy across themes. Use the
Apple HIG and Material 3 spacing and touch conventions for new controls.

- Use 4 px steps and an 8 px rhythm. Leave 16 px around compact content and
  24 px around wider content. Cap the shell at 1120 px and prose at 72ch.
- Stack project cards and note tracks on compact screens. Wrap the header
  below 700 px on Bench and 768 px on Orbit and Press. Let the shelf add
  columns when a card can keep 290 px.
- Use 4 px corners for tags, 8 px for panels and 12 px for the shell. Alternate
  themes may use square corners to evoke a chart or a printed page.
- Use local sans for body text (14–16 px) and local mono for labels (11–12 px).
  Keep project titles between 16 and 24 px. Scale display titles from 32 to
  80 px, with tighter tracking at large sizes. Press uses a serif for titles
  and reading text.
- Use the existing CSS variables for backgrounds, text, rules, accents and
  status colors. Keep text labels beside status marks. Aim for 4.5:1 body
  contrast and 3:1 for large type. Preserve keyboard focus and reduced motion.
- Use at least 44 px hit areas and 8 px gaps for preview controls. Keep the
  preview outside the public interface and the visitor's saved theme.
- Check dark and light modes at 320, 390, 768 and 1280 px. Compare project
  filtering, note navigation and search before and after a theme change.
