#!/usr/bin/env python3
"""Validates this Skill's Web scope, file links, and basic framework coverage."""
from pathlib import Path
import json, re, sys
root = Path(__file__).resolve().parents[2]
required = [
 'SKILL.md','knowledge/guides/framework-support-matrix.md',
 'knowledge/guides/framework-vue-nuxt.md','knowledge/guides/framework-react-next.md',
 'knowledge/guides/framework-other-web.md','knowledge/guides/stack-guide-11-items.md',
 'knowledge/guides/animation-engine-selection.md','knowledge/guides/animation-integration-lifecycle.md',
 'knowledge/guides/ai-frontend-prompt-policy.md','knowledge/guides/quality-antipatterns-by-page-type.md',
 'laboratory/examples/prompt-library-web.md','resources/data/framework-decision.json',
 'laboratory/examples/blueprints/vue/UiButton.vue','laboratory/examples/blueprints/react/UiButton.tsx',
 'resources/data/motion-effects.json','laboratory/diagnostics/motion-gallery.html',
 'knowledge/guides/creative-component-libraries.md','knowledge/guides/enterprise-ui-library-guide.md',
 'laboratory/examples/creative-library-recipes-react-vue.md','laboratory/diagnostics/creative-effects-gallery.html'
]
errors=[]
for path in required:
 if not (root/path).is_file(): errors.append(f'File missing: {path}')
dec=json.loads((root/'resources/data/framework-decision.json').read_text('utf-8'))
for n in ['vue3','nuxt','react','next','svelte','sveltekit','angular','solid','astro','vanilla']:
 if n not in dec['supported']: errors.append(f'Framework unsupported: {n}')
for md in root.rglob('*.md'):
 source=md.read_text('utf-8')
 for path in re.findall(r'(?<![\w/])(?:knowledge/guides|laboratory/examples|laboratory/diagnostics|resources/data|resources/schemas|resources/styles|resources/templates|resources/references|laboratory/fixtures|resources/schemas|resources/styles|resources/templates|resources/references|laboratory/fixtures|verification/tools)/[a-zA-Z0-9_./-]+\.(?:md|css|html|json|vue|tsx|py)',source):
  path=path.rstrip('.,;')
  if not (root/path).exists(): errors.append(f'Broken link in {md.relative_to(root)}: {path}')
# README syntax checks: GitHub renders escaped backticks literally,
# so ensure fenced examples and inline code are not accidentally escaped.
readme = (root / 'README.md').read_text('utf-8')
if chr(92) + chr(96) in readme:
 errors.append('README.md contains escaped backticks; fenced or inline Markdown may render as plain text')
open_fence = None
for line_no, line in enumerate(readme.splitlines(), 1):
 if not line.startswith('```'):
  continue
 if open_fence is None:
  if not re.fullmatch(r'```[a-zA-Z0-9_+-]*', line):
   errors.append(f'Invalid README code fence opener at line {line_no}: {line!r}')
  open_fence = line_no
 elif line == '```':
  open_fence = None
 else:
  errors.append(f'Unclosed README code fence at line {open_fence}; invalid closer at line {line_no}')
if open_fence is not None:
 errors.append(f'Unclosed README code fence starting at line {open_fence}')

motion=json.loads((root/'resources/data/motion-effects.json').read_text('utf-8'))
print('Motion JSON root:',type(motion).__name__)
print('Web frameworks:', ', '.join(dec['supported']))
print('Required files:',len(required))
print('Errors:',len(errors))
for e in errors[:40]: print(' -',e)
sys.exit(1 if errors else 0)
