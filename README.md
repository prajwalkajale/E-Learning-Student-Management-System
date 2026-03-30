# E-Learning Progress Monitor (Basic)

## Setup
```
pip install -r requirements.txt
mysql -u root -p < setup.sql
```

Edit `DB_PASSWORD` in `main.py`, then:
```
python main.py
```

## Project Structure
```
elms_basic/
├── main.py              ← menu-driven app
├── setup.sql            ← database + sample data
├── requirements.txt
└── modules/
    ├── student.py       ← Encapsulation + Inheritance + Polymorphism
    ├── course.py        ← Abstraction (ABC)
    ├── database.py      ← MySQL + exception handling
    └── analytics.py     ← numpy + pandas + lambda
```

## OOP Pillars
| Pillar | Where |
|---|---|
| Encapsulation | `Student` — `__name`, `__email` private with getters/setters |
| Abstraction | `Course` ABC — `get_type()` and `get_fee()` are abstract |
| Inheritance | `PremiumStudent` extends `Student` |
| Polymorphism | `PremiumStudent.display()` overrides `Student.display()` |

## Features
- Add / view students (regular + premium)
- Add / view courses (free + paid)
- Add / update scores
- Progress report with numpy stats and pandas DataFrame
