# Design System

## Nexus Analytics --- Night Black, Moon White, and Bioluminescent Blue

**Design direction:** Premium, precise, calm, technical, and
trustworthy.\
**Primary product surfaces:** Data dashboards, source configuration,
data catalog, semantic studio, AI analytics workspace, and
administration.

## 1. Design Philosophy

### 1.1 Visual identity

The interface should feel like a high-quality analytical workspace
rather than a generic chatbot or a dense enterprise database console.

The visual language combines: - Night Black backgrounds for depth and
focus. - Moon White surfaces and text for clarity. - Bioluminescent Blue
as the signature accent. - Restrained status colors for success,
warning, and failure. - Thin borders and subtle elevation instead of
heavy shadows. - Consistent spacing and typography. - Clear data
hierarchy and readable tables.

### 1.2 Design principles

1.  **Clarity before decoration:** Every visual element should help
    users understand data or take an action.
2.  **Trust through visibility:** Show source, freshness, metric
    definition, and execution state.
3.  **Progressive disclosure:** Business users see simple explanations
    first; technical details are available when requested.
4.  **Consistency:** The same state, control, and data type should look
    and behave consistently across the product.
5.  **Low visual noise:** Avoid unnecessary gradients, glows, excessive
    borders, and competing accent colors.
6.  **Responsive layouts:** Prioritize desktop analytics while
    maintaining usable tablet and mobile views.
7.  **Accessible by default:** Keyboard navigation, visible focus,
    contrast, and semantic markup are not optional.

## 2. Color Palette

### 2.1 Night Black --- Background tones

  Token            Hex         Usage
  ---------------- ----------- --------------------------------------
  `night-950`      `#070A12`   Main application background
  `night-900`      `#0B1020`   Sidebar and large background regions
  `night-850`      `#10182A`   Secondary background
  `night-800`      `#151F33`   Elevated dark surface
  `night-750`      `#1B2940`   Hovered or selected dark surface
  `night-border`   `#26334A`   Borders and separators

### 2.2 Moon White --- Text and surfaces

  Token        Hex         Usage
  ------------ ----------- --------------------------------------------
  `moon-50`    `#F7FAFF`   Primary light surface
  `moon-100`   `#EAF0F8`   Secondary light surface
  `moon-200`   `#D7E0ED`   Muted light text
  `moon-300`   `#B7C4D6`   Secondary text on dark backgrounds
  `moon-400`   `#8E9DB2`   Muted text and metadata
  `moon-500`   `#68788F`   Disabled text, only where contrast permits

### 2.3 Bioluminescent Blue --- Accent

  -------------------------------------------------------------------------
  Token                   Hex                       Usage
  ----------------------- ------------------------- -----------------------
  `bio-300`               `#7DD3FC`                 Bright highlights on
                                                    dark surfaces

  `bio-400`               `#38BDF8`                 Hover and secondary
                                                    accent

  `bio-500`               `#0EA5E9`                 Primary accent

  `bio-600`               `#0284C7`                 Primary button and
                                                    active state

  `bio-700`               `#0369A1`                 Pressed/darker state

  `bio-glow`              `rgba(14,165,233,0.20)`   Restrained focus or
                                                    highlight glow
  -------------------------------------------------------------------------

Blue should identify primary actions, links, active navigation, selected
data, and interactive analytical elements. Do not use a glow behind
every card or control.

### 2.4 Status colors

  Purpose   Hex         Usage
  --------- ----------- ----------------------------------------------
  Success   `#22C55E`   Completed sync, validated dataset
  Warning   `#F59E0B`   Stale data, schema drift, attention required
  Error     `#F87171`   Failed job, invalid configuration
  Info      `#60A5FA`   Informational notice
  Neutral   `#94A3B8`   Pending, disabled, unknown

Status must not be conveyed by color alone. Include a label or icon.

### 2.5 Semantic color tokens

``` css
:root {
  --background: #070A12;
  --surface: #0B1020;
  --surface-raised: #10182A;
  --surface-hover: #151F33;
  --border: #26334A;

  --text-primary: #F7FAFF;
  --text-secondary: #B7C4D6;
  --text-muted: #8E9DB2;

  --accent: #0EA5E9;
  --accent-hover: #0284C7;
  --accent-soft: rgba(14, 165, 233, 0.14);

  --success: #22C55E;
  --warning: #F59E0B;
  --danger: #F87171;
  --info: #60A5FA;
}
```

A light theme may be added later. The initial visual identity is
dark-first, but component contrast and token naming should not prevent a
future light theme.

## 3. Typography

### 3.1 Font pairing

**Headings:** Space Grotesk\
**Body and UI:** Inter

Both are modern sans-serif families with clear technical character. Use
local or optimized font loading and define robust system fallbacks.

### 3.2 Type scale

  Style               Size   Weight   Line height Usage
  ------------ ----------- -------- ------------- -------------------------------
  H1                 36 px      600         44 px Page title
  H2                 28 px      600         36 px Main section
  H3                 22 px      600         30 px Card or subsection title
  H4                 18 px      600         26 px Small section heading
  Body large         16 px      400         26 px Main descriptions
  Body               14 px      400         22 px Default UI text
  Body small         13 px      400         20 px Supporting descriptions
  Caption            12 px      400         18 px Metadata and timestamps
  Label              12 px      600         16 px Form labels and table headers
  Metric         30--36 px      600          1.15 KPI values

Do not use very small text for important information. Table content
should normally be at least 13--14 px.

### 3.3 Typography rules

-   Use Space Grotesk for prominent headings only.
-   Use Inter for body copy, controls, data tables, and forms.
-   Use tabular numerals for financial values, counts, and timestamps.
-   Use monospace for SQL, identifiers, and technical values.
-   Avoid long paragraphs in dashboard cards.
-   Keep line lengths readable in documentation and explanatory content.

## 4. Spacing System

Use a base spacing unit of **4 px**.

  Token           Size
  ------------ -------
  `space-1`       4 px
  `space-2`       8 px
  `space-3`      12 px
  `space-4`      16 px
  `space-5`      20 px
  `space-6`      24 px
  `space-8`      32 px
  `space-10`     40 px
  `space-12`     48 px
  `space-16`     64 px
  `space-20`     80 px
  `space-24`     96 px

### Layout guidance

-   Main page padding: 24--32 px on desktop.
-   Sidebar width: approximately 240--260 px.
-   Standard card padding: 20--24 px.
-   Form field vertical spacing: 16 px.
-   Table cell horizontal padding: 12--16 px.
-   Dashboard grid gap: 16--24 px.
-   Modal padding: 24 px.
-   Mobile page padding: 16 px.

## 5. Component Design Rules

### 5.1 Buttons

Primary: - Bioluminescent Blue background. - Dark or white text chosen
for verified contrast. - 8 px radius. - 40--44 px standard height. -
Clear hover, active, disabled, and loading states.

Secondary: - Night surface background. - Subtle border. - Moon White
text.

Tertiary: - Transparent background. - Blue text for low-emphasis
actions.

Danger: - Reserved for destructive actions. - Requires clear labeling
and confirmation for irreversible operations.

Rules: - Use action-oriented labels such as "Connect source" and
"Publish model". - Prevent repeated submissions while a request is in
progress. - Keep a visible focus ring. - Do not use icon-only buttons
without accessible names or tooltips.

### 5.2 Inputs and forms

-   Night surface background.
-   Visible label above the input.
-   Subtle border with blue focus state.
-   8 px radius.
-   40--44 px height for standard controls.
-   Help text for technical settings.
-   Inline validation near the relevant field.
-   Distinguish required and optional fields.
-   Password and credential fields must not be prefilled from unsafe
    browser state.
-   Show connection-test results without exposing credential values.

### 5.3 Cards

-   Surface: `night-850` or `night-800`.
-   Border: `night-border`.
-   Radius: 12--16 px.
-   Padding: 20--24 px.
-   Shadow: minimal.
-   Hover elevation only for clickable cards.
-   Keep status, title, supporting information, and actions visually
    distinct.

### 5.4 Data tables

Tables are a primary product interface.

-   Sticky header for long tables.
-   Clear column labels.
-   Right-align numeric values.
-   Use tabular numerals.
-   Provide sorting and filtering where useful.
-   Support horizontal scrolling on smaller screens.
-   Use restrained row hover.
-   Distinguish null, missing, and zero values.
-   Show row counts and pagination.
-   Provide column type and sensitivity indicators.
-   Avoid truncating important identifiers without an inspection path.

### 5.5 Modals and dialogs

-   Use for focused tasks, confirmations, and short forms.
-   Avoid placing complex multi-stage workflows in a single modal.
-   Include a clear title and close action.
-   Trap focus while open.
-   Return focus to the initiating control.
-   Confirm destructive actions with clear consequences.
-   Prefer full pages or side panels for complex semantic-model editing.

### 5.6 Badges and status indicators

-   Use neutral styling by default.
-   Use success, warning, and error colors only for meaningful states.
-   Always pair status color with readable text.
-   Do not use badges as decoration.

### 5.7 AI response cards

Every analytical response should separate: 1. Direct answer. 2.
Visualization. 3. Supporting result table. 4. Metric definition and
filters. 5. Source and freshness information. 6. Query details,
available on demand.

Do not visually present an AI-generated suggestion as a verified result.

## 6. Iconography and Imagery

### 6.1 Icons

Use Lucide icons consistently.

Examples: - Database: data sources. - FileSpreadsheet: Excel and CSV. -
Workflow: ingestion and pipelines. - Network: relationships. -
ScanSearch: data understanding. - Calculator: metrics. - MessageSquare:
analytics assistant. - ChartNoAxesCombined: analytics. - ShieldCheck:
security. - Activity: monitoring.

Rules: - Use consistent 16, 18, and 20 px sizes. - Use stroke icons
rather than mixing icon styles. - Avoid decorative icon overload. - Pair
unfamiliar icons with text labels.

### 6.2 Imagery

The product is primarily data-centric. Avoid generic stock photography.

Use: - Data-flow diagrams. - Small abstract data-network
illustrations. - Empty-state illustrations. - Carefully designed charts
and visual explanations. - Product screenshots in documentation.

Avoid: - Large decorative illustrations on analytics pages. -
Unnecessary gradients behind data. - Images that compete with charts and
tables. - Visuals that imply capabilities the product does not have.

## 7. Animation and Interaction Principles

-   Prefer CSS transitions for ordinary UI interactions.
-   Standard hover/focus transitions: 120--180 ms.
-   Small panel transitions: 160--220 ms.
-   Modal transitions: 180--240 ms.
-   Use skeletons for loading content.
-   Use progress indicators for long-running ingestion.
-   Use subtle animated status only for genuinely active processes.
-   Do not animate large datasets or every dashboard card.
-   Support `prefers-reduced-motion`.
-   Never use animation as the only indication of progress or state.

### Important interaction patterns

**Source connection:** show validation, then asset discovery, then
ingestion status.

**Ingestion:** show distinct stages such as Extracting, Preparing,
Validating, Publishing, and Completed.

**Understanding:** show discovered schemas and profiles as they become
available.

**Semantic review:** show proposed, approved, rejected, and outdated
relationships distinctly.

**Analytics:** show a clear distinction between planning, executing, and
explaining. Never imply a result is ready before execution succeeds.

## 8. Accessibility Rules

Target WCAG 2.2 AA for key workflows.

-   Normal text contrast: at least 4.5:1.
-   Large text contrast: at least 3:1.
-   UI boundaries and meaningful graphical elements: target at least 3:1
    against adjacent colors.
-   Keyboard navigation for all interactive controls.
-   Visible focus indicators.
-   Correct heading hierarchy.
-   Labels associated with form controls.
-   Accessible names for icon-only controls.
-   Dialog focus management.
-   Error messages associated with fields.
-   No color-only status communication.
-   Screen-reader-friendly loading and status announcements.
-   Reduced-motion support.
-   Minimum comfortable touch target around 44 × 44 px where practical.

## 9. Responsive Design

Desktop is the primary analytical environment.

-   Desktop: full sidebar and multi-column dashboard.
-   Tablet: collapsible sidebar and reduced dashboard columns.
-   Mobile: single-column layout, simplified navigation, horizontally
    scrollable data tables, and usable chat.

Do not simply shrink desktop tables until they become unreadable.
Provide a mobile-friendly table inspection pattern.

## 10. Design Acceptance Checklist

A component is ready when: - It uses the defined tokens. - It has
default, hover, focus, active, disabled, loading, and error states where
applicable. - It is keyboard accessible. - It has readable contrast. -
It works at supported viewport sizes. - It uses consistent spacing and
typography. - It does not hide important data behind color or
animation. - It has an empty state where relevant. - It has an error
state where relevant. - It does not imply unsupported product
functionality.
