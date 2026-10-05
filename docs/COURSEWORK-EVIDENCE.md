# FitSync Coursework Evidence

## Information Architecture

```text
Home
├── Timetable
│   └── Class Detail
│       └── Book a spot (prototype action)
└── Create Class (manager)
```

Main flows: Gym Member → Home → Timetable → Class Detail → booking action. Fitness Instructor → Timetable → Class Detail → roster/room/time. Gym Manager → Create Class → complete scheduling form.

## Personas
- **Gym Member:** needs a readable mobile timetable, intensity, availability and quick class details.
- **Fitness Instructor:** needs teaching times, room assignments and enrolled-member roster.
- **Gym Manager:** needs a structured form for class, instructor, room, date/time and safe capacity.

## Trunk Test
A user landing on any page should immediately know: what site this is, what page they are on, the main sections, available navigation, their location in the site, and how to continue. FitSync supports this with the persistent logo/name, H1, navigation, `aria-current="page"` and a breadcrumb on Class Detail.

## WCAG AA contrast evidence
Normal text target: 4.5:1.

| Foreground | Background | Ratio | Result |
|---|---|---:|---|
| White `#FFFFFF` | Navy `#0B1F33` | 16.69:1 | Pass |
| White `#FFFFFF` | Blue `#0D5EA6` | 6.63:1 | Pass |
| Text `#152536` | Background `#F5F8FA` | 14.59:1 | Pass |
| Muted `#526475` | Background `#F5F8FA` | 5.73:1 | Pass |
| Text `#152536` | White `#FFFFFF` | 15.56:1 | Pass |
| Blue `#0D5EA6` | Background `#F5F8FA` | 6.21:1 | Pass |

Other accessibility work includes semantic landmarks, skip link, visible keyboard focus, descriptive alt text, labelled controls, required-field validation and active navigation state.

## Responsive testing targets
Use browser DevTools at approximately 390px mobile, 768px tablet and 1440px desktop. Below 768px the schedule/details stack, navigation wraps and the manager form collapses appropriately.

## Local QA
The packaged final version passed local checks for HTML5 doctype, language declaration, viewport meta, one H1 per page, semantic header/nav/main/footer, Bootstrap CSS, external custom CSS, no JavaScript, active navigation, skip link, image alt attributes, internal links, local image files and matching form labels.

## Figma
Working high-fidelity file: https://www.figma.com/design/EeXaMbn1K629ahIaJ5QJkb

The downloadable submission ZIP contains eight grayscale low-fidelity SVG wireframes for the same four pages, desktop and mobile, plus high-fidelity previews and responsive screenshots.

## Final online evidence still required
The final university evidence should include W3C validation and WAVE results from the final hosted site. These are not falsely marked as passed because they require online/hosted access.