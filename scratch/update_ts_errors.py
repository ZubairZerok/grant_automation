import re

# Fix methods page
with open('app/src/app/methods/page.tsx', 'r', encoding='utf-8') as f:
    methods_code = f.read()

# Fix duplicates
methods_code = methods_code.replace('BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, LineChart, Line, Legend, CartesianGrid, BarChart, Bar', 'BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell, LineChart, Line, Legend, CartesianGrid')

# Check if categoryData definition exists, if not, add it back inside the component
if 'const categoryData' not in methods_code:
    hook_end = 'const topToolNames = new Set<string>();'
    insertion = '  const categoryData = Object.entries(data?.category_distribution || {}).map(([name, value]) => ({ name, value }));\n  const topToolNames = new Set<string>();'
    methods_code = methods_code.replace(hook_end, insertion)

with open('app/src/app/methods/page.tsx', 'w', encoding='utf-8') as f:
    f.write(methods_code)

# Fix business page
with open('app/src/app/business/page.tsx', 'r', encoding='utf-8') as f:
    business_code = f.read()

if 'XAxis, YAxis' not in business_code:
    business_code = business_code.replace('BarChart, Bar, Tooltip', 'BarChart, Bar, XAxis, YAxis, Tooltip')

with open('app/src/app/business/page.tsx', 'w', encoding='utf-8') as f:
    f.write(business_code)

