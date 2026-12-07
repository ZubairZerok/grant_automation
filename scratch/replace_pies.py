import re

def replace_pie(file_path, opp_key, data_key, name_key):
    with open(file_path, 'r', encoding='utf-8') as f:
        code = f.read()

    # Replace imports
    if 'PieChart' in code:
        code = re.sub(r'PieChart,\s*Pie(?:,\s*Cell)?(?:,\s*Legend)?', 'BarChart, Bar', code)

    # Regex to find ResponsiveContainer with PieChart
    pattern = re.compile(r'<ResponsiveContainer[^>]*>.*?<PieChart>.*?</PieChart>.*?</ResponsiveContainer>', re.DOTALL)
    
    if opp_key == 'opp_types':
        var_name = "data?.opp_types"
    elif opp_key == 'methods':
        var_name = "categoryData"
    elif opp_key == 'business':
        var_name = "data?.by_type"

    bar_new = f'''<ResponsiveContainer width="100%" height={{200}}>
              <BarChart layout="vertical" data={{{var_name} || []}} margin={{{{ top: 0, right: 20, left: 0, bottom: 0 }}}}>
                <XAxis type="number" hide />
                <YAxis dataKey="{name_key}" type="category" axisLine={{false}} tickLine={{false}} tick={{{{ fontSize: 11, fill: "var(--gray-dark)" }}}} width={{110}} />
                <Tooltip cursor={{{{ fill: "rgba(0,0,0,0.02)" }}}} contentStyle={{{{ borderRadius: 8, border: "none", boxShadow: "var(--shadow-sm)" }}}} />
                <Bar dataKey="{data_key}" fill="var(--green-mid)" radius={{[0, 4, 4, 0]}} barSize={{20}} />
              </BarChart>
            </ResponsiveContainer>'''

    code = pattern.sub(bar_new, code)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(code)

replace_pie('app/src/app/page.tsx', 'opp_types', 'count', 'type')
replace_pie('app/src/app/methods/page.tsx', 'methods', 'value', 'name')
replace_pie('app/src/app/business/page.tsx', 'business', 'count', 'type')
