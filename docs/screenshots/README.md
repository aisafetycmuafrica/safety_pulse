# Screenshots

Rendered from [../frontend-design/design-preview.html](../frontend-design/design-preview.html) (sample data).
When the real app exists, add real screenshots here with the same names, plus a `-v2-app` suffix.

| Desktop | |
|---|---|
| Home (For you) ![](desktop-home.png) | Home, dark ![](desktop-home-dark.png) |
| Opportunities ![](desktop-opportunities.png) | Item detail ![](desktop-item-detail.png) |
| Ask SafetyPulse ![](desktop-ask.png) | Admin · Sources ![](desktop-admin-sources.png) |

| Mobile | |
|---|---|
| ![](mobile-home.png) | ![](mobile-opportunities.png) |

Regenerate (needs Chrome):

```bash
F="file://$PWD/docs/frontend-design/design-preview.html"
google-chrome --headless=new --hide-scrollbars --window-size=1440,1000 \
  --screenshot=docs/screenshots/desktop-home.png "$F?shot=1#home"
# screens: home | opps | detail | ask | admin   params: theme=dark, device=mobile
```
