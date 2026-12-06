# Glisse components in React

## Adoption and state

Use the package version already chosen by the target project. For a new optical treatment, establish its role and authority using [the optics guide](liquid-glass-optics.md). An existing Glisse control can be inspected and repaired within the scope of the request. For Vue, Svelte and other stacks, preserve the framework's controls and consult the optics guide if the material itself needs work.

Import public components from `glisse`. The [export list](../../resources/vendor/glisse/src/index.ts) identifies available parts. The [component reference](../../resources/vendor/glisse/docs/components.md) documents each prop. The [local inventory](../../resources/vendor/glisse/UPSTREAM.json) pins MIT Glisse 1.0.2 and records MauForma's segment geometry and menu patches. The lab imports that local tree. Check the project's resolved package before relying on a local fix.

Keep one owner for each editable value. Glisse passes the new value directly to `onValueChange`, `onCheckedChange` or `onOpenChange`. Use the matching `defaultValue`, `defaultChecked` or `defaultOpen` for uncontrolled behavior. Give icon buttons, fields, groups and overlays an accessible name in the product's language. For detailed exceptions see the [composition rules](../../resources/vendor/glisse/docs/rules/composition.md) and [accessibility rules](../../resources/vendor/glisse/docs/rules/accessibility.md).

## Choice and navigation

Use `SegmentedControl` for mutually exclusive values. Give every `TabBar` item a stable value. Choose the mode by what the item opens:

- **Route destinations:** Give **every item** a real `href` so Glisse renders navigation links and applies `aria-current="page"` to the selected link. Derive the controlled `value` from the current route so direct links and browser back/forward select the right destination. Pass the router's link component through `link` when the project needs it.
- **Local panels:** Omit `href` on all items to use Glisse's `tablist`, `tab` and `aria-selected` semantics. Connect the selected value to the corresponding accessible content panel. Use one mode per bar and verify the integrated keyboard and panel behavior.

Check that the lens aligns with the selected label at the first and last positions after resizing its parent. The lab's local segment patch matters when flex or grid stretches the bar. Use `RadioGroup` for visible alternatives, `Select` for a compact native list and `Combobox` for filtered choices. A combobox distinguishes the selected value (`onValueChange`, including null) from typed text (`onInputValueChange`). Preserve native list behavior on the target platform.

For a sidebar, place `Sidebar` and `SidebarInset` inside `SidebarProvider`. Keep the selected destination on `Sidebar` and expansion on the provider. Follow the [Sidebar part hierarchy](../../resources/vendor/glisse/docs/components.md#sidebar).

## Menus and overlays

`Menu` supplies the “more” trigger and opens beside it. Supply `items` with `onSelect`. Choose logical alignment to suit the trigger. Keep the popup clear of clipping ancestors and open it near both viewport edges to check the final item and keyboard focus. `ContextMenu` attaches to the subject of a right-click or long press. Use `Dialog` for a question and `Modal` for an editing panel.

For a bottom sheet, a regular `Button` opens the same state that `Sheet` updates when dismissed. Give the sheet a title or accessible name and provide a visible close action. After dismissal, verify focus returns to its trigger or a meaningful successor if that trigger was removed. Hook the primary action to the real operation.

```tsx
const [open, setOpen] = useState(false);
return <>
  <Button onClick={() => setOpen(true)}>Share album</Button>
  <Sheet title="Share album" open={open} onOpenChange={setOpen}>
    <label>Allow comments <Switch defaultChecked /></label>
    <Button onClick={() => setOpen(false)}>Done</Button>
  </Sheet>
</>;
```

## Scrolling under a toolbar

Place `Toolbar` over the top of a relatively positioned, height-constrained container. Make `ScrollArea` its sibling. Give both the same bar depth, accounting for the toolbar's padding. Content starts below the bar and softens across its full depth as it passes underneath. Omitting `bar` requests the small edge effect. Keep toolbar controls readable and allow the last item to scroll into view.

```tsx
<div style={{ position: "relative", display: "flex", flexDirection: "column", height: 320 }}>
  <Toolbar aria-label="Notes" items={[<ToolbarTitle title="Notes" />]}
    style={{ position: "absolute", inset: "0 0 auto", height: 56, zIndex: 1 }} />
  <ScrollArea bar={56}>{rows}</ScrollArea>
</div>
```

## Fields, actions and feedback

Use `Input` or `SearchField` for text, `Slider` for a range and `Stepper` for increments. A `Switch` changes a setting immediately and a `Checkbox` marks an option. Preserve the field's label, value and submission semantics. Use `Button` for actions, including icon, filled, loading and destructive variants. Use `Progress` for an amount (`value={0.4}` with the default maximum means 40%) and `Spinner` for activity of unknown duration.

## Material and theme

`Glass` supplies a surface where there is no existing component for the task. Glisse controls already render their own glass. Anchor the shape with its border radius. Where optical sampling is needed, mark the supported actual backdrop with `data-glisse-backdrop` and compare readable same-origin or CORS-enabled media with refraction on and off. Select regular or clear against the actual background. See the [optical implementation and fallback paths](liquid-glass-optics.md).

Use semantic foreground, background and accent tokens. The lab uses neutral charcoal surfaces for its dark region. Follow the product palette and set `data-theme` on a common ancestor such as the document root so menus and overlays share the theme. Check foreground contrast, keyboard focus and reduced motion in the working product. The [theme reference](../../resources/vendor/glisse/docs/theming.md) lists supported variables. The [interactive catalog](../../laboratory/examples/glisse-showcase/README.md) provides local examples of all 23 families.
