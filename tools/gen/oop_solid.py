import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
S = 'SOLID & Principles'
T_ = []

# S
T_.append(T('srp', S, '1️⃣', 'S: Single Responsibility', 'A class should have one, and only one, reason to change.',
 [('Statement', 'Each class does one job. "Reason to change" means one stakeholder or concern (business rules vs persistence vs formatting).', 'A chef cooks; a cashier takes money. Not the same person for both.'),
  ('Smell', 'A class with "And" in its name or methods that touch unrelated things: calculate salary, save to DB, and print a report.'),
  ('Refactor', 'Split into small classes and let a coordinator use them. Each is easier to test and change.'),
  ('Balance', 'Do not split so far that you get dozens of one-method classes. Split along real axes of change.')],
 [D('Employee does everything -> split', [('E', 320, 50, 'Employee', ['calcPay()', 'saveToDb()', 'printReport()'], 200), ('P', 110, 240, 'PayCalculator', ['calcPay()'], 170), ('R', 320, 240, 'EmployeeRepo', ['save()'], 170), ('F', 530, 240, 'ReportPrinter', ['print()'], 170)],
   [('E', 'P', 'uses', True), ('E', 'R', 'uses', True), ('E', 'F', 'uses', True)],
   [('Bad: one class mixes pay rules, persistence and reporting.', 'E:error'), ('Three reasons to change: finance, DBA, UI team.', 'E:error', ''), ('Extract the pay logic.', 'P:new', 'E-P:active'), ('Extract persistence.', 'R:new', 'E-R:active'), ('Extract reporting. Employee is now plain data.', 'F:new E:found', 'E-F:active')], vb=(680, 320))],
 [E('SRP refactor', java='// Bad\nclass Employee {\n    double calcPay() {...}\n    void saveToDb() {...}\n    String report() {...}\n}\n// Good\nclass Employee { String name; double rate; }\nclass PayCalculator { double pay(Employee e) {...} }\nclass EmployeeRepo { void save(Employee e) {...} }\nclass ReportPrinter { String print(Employee e) {...} }')],
 ['One class, one reason to change.', 'Split by axes of change.', 'Small classes are easier to test.'], ['Over-splitting into trivial classes.']))

# O
T_.append(T('ocp', S, '2️⃣', 'O: Open/Closed', 'Open for extension, closed for modification: add features by adding code, not editing old code.',
 [('Statement', 'You should be able to add new behaviour without changing tested existing classes.', 'A power strip: add devices without rewiring the house.'),
  ('Smell', 'A growing if/else or switch on type (if shape == CIRCLE ... else if SQUARE ...). Every new type edits the same method.'),
  ('Refactor', 'Introduce an abstraction (interface) and one class per variant. Callers use polymorphism.'),
  ('Tools', 'Strategy, Decorator, Template Method and plug-in architectures follow OCP.')],
 [D('Switch on type -> polymorphism', [('A', 130, 60, 'AreaCalc', ['if circle ...', 'else if square ...'], 200), ('I', 400, 60, '<<interface>> Shape', ['+ area()'], 200), ('C', 260, 250, 'Circle', ['+ area()'], 130), ('Q', 440, 250, 'Square', ['+ area()'], 130), ('T', 600, 150, 'Triangle (new)', ['+ area()'], 130)],
   [('C', 'I', 'implements', True), ('Q', 'I', 'implements', True), ('T', 'I', 'implements', True), ('A', 'I', 'uses', False)],
   [('Bad: AreaCalc must be edited for every new shape.', 'A:error'), ('Introduce the Shape abstraction.', 'I:new', 'A-I:active'), ('Move each branch into its own class.', 'C:new Q:new', 'C-I:active Q-I:active'), ('Adding Triangle edits nothing existing.', 'T:new', 'T-I:active'), ('AreaCalc just loops over Shapes: closed for modification.', 'A:done')], vb=(700, 320))],
 [E('OCP with Shape', java='// Bad\ndouble area(Object s) {\n    if (s instanceof Circle c) return Math.PI * c.r * c.r;\n    else if (s instanceof Square q) return q.s * q.s;\n    throw new IllegalArgumentException();\n}\n// Good\ninterface Shape { double area(); }\nclass Circle implements Shape { public double area() { return Math.PI * r * r; } }\ndouble total(List<Shape> l) { return l.stream().mapToDouble(Shape::area).sum(); }', py='class Shape:\n    def area(self): raise NotImplementedError\nclass Circle(Shape):\n    def area(self): return 3.14 * self.r ** 2')],
 ['Add by extending, not editing.', 'Replace type switches with polymorphism.', 'Needs the right abstraction up front.'], ['Abstracting before any variation exists (see YAGNI).']))

# L
T_.append(T('lsp', S, '3️⃣', 'L: Liskov Substitution', 'Subtypes must be usable wherever the parent type is expected, without surprises.',
 [('Statement', 'If S is a subtype of T, objects of T can be replaced with S without breaking correctness.', 'If it looks like a duck and quacks, but needs batteries, you have the wrong abstraction.'),
  ('Classic violation', 'Square extends Rectangle: setWidth(5) also changes height, so code expecting independent width and height breaks. Or Penguin extends Bird with fly() that throws.'),
  ('Rules', 'Do not strengthen preconditions, do not weaken postconditions, keep invariants, do not throw new unexpected exceptions.'),
  ('Fix', 'Re-model: extract a common abstraction (Shape) or split interfaces (Flyer vs Bird). Prefer composition when is-a is shaky.')],
 [D('Penguin that cannot fly', [('B', 160, 50, 'Bird', ['+ fly()'], 170), ('Pg', 160, 250, 'Penguin', ['+ fly() throws!'], 190), ('B2', 470, 50, 'Bird', ['+ eat()'], 170), ('F', 560, 150, '<<interface>> Flyer', ['+ fly()'], 190), ('Sp', 400, 250, 'Sparrow', None, 130), ('Pg2', 560, 300, 'Penguin', None, 130)],
   [('Pg', 'B', 'extends', False), ('Sp', 'B2', 'extends', False), ('Pg2', 'B2', 'extends', False), ('Sp', 'F', 'implements', True)],
   [('Bad: Penguin extends Bird, but fly() throws.', 'Pg:error B:active', 'Pg-B:error'), ('Code like birds.forEach(Bird::fly) now crashes: not substitutable.', 'Pg:error'), ('Fix: Bird has only what all birds do.', 'B2:new'), ('Flyer is a separate capability.', 'F:new', ''), ('Sparrow is Bird + Flyer; Penguin is only Bird. Safe everywhere.', 'Sp:found Pg2:found', 'Sp-B2:active Sp-F:active Pg2-B2:active')], vb=(680, 340))],
 [E('LSP violation and fix', java='// Violation\nclass Rectangle { void setW(int w){this.w=w;} void setH(int h){this.h=h;} }\nclass Square extends Rectangle {\n    void setW(int w){this.w=w; this.h=w;}  // surprises callers\n}\nvoid grow(Rectangle r){ r.setW(5); r.setH(2); assert r.area()==10; } // fails for Square\n\n// Fix: share an abstraction, not a mutable parent\ninterface Shape { int area(); }\nrecord Rect(int w, int h) implements Shape { public int area(){return w*h;} }\nrecord Sq(int s) implements Shape { public int area(){return s*s;} }')],
 ['Subtypes must honour the parent\'s contract.', 'Throwing UnsupportedOperationException is a smell.', 'Re-model instead of forcing is-a.'], ['Judging is-a by real-world words instead of behaviour.']))

# I
T_.append(T('isp', S, '4️⃣', 'I: Interface Segregation', 'Clients should not be forced to depend on methods they do not use.',
 [('Statement', 'Prefer several small, focused interfaces over one fat interface.', 'A remote with 80 buttons when you need 3.'),
  ('Smell', 'Implementers with empty or throwing methods because the interface asks for too much (Robot implements Worker.eat()).'),
  ('Refactor', 'Split Worker into Workable and Eatable. Classes implement just what they support.'),
  ('Benefit', 'Less coupling, easier mocking, no accidental breakage when an unrelated method changes.')],
 [D('Fat interface split', [('W', 320, 50, '<<interface>> Worker', ['+ work()', '+ eat()'], 200), ('H', 140, 220, 'Human', ['work, eat'], 140), ('R', 500, 220, 'Robot', ['work, eat?!'], 150), ('Wk', 100, 60, 'Workable', ['+ work()'], 130), ('Et', 560, 60, 'Eatable', ['+ eat()'], 130)],
   [('H', 'W', '', True), ('R', 'W', '', True)],
   [('Bad: Worker has both work() and eat().', 'W:error'), ('Robot must implement eat() though it cannot eat.', 'R:error', 'R-W:error'), ('Split into Workable and Eatable.', 'Wk:new Et:new W:remove'), ('Human implements both; Robot only Workable.', 'H:found R:found', 'H-W:dim R-W:dim')], vb=(680, 300))],
 [E('ISP refactor', java='// Bad\ninterface Worker { void work(); void eat(); }\nclass Robot implements Worker {\n    public void work() {...}\n    public void eat() { throw new UnsupportedOperationException(); }\n}\n// Good\ninterface Workable { void work(); }\ninterface Eatable { void eat(); }\nclass Robot implements Workable { public void work() {...} }\nclass Human implements Workable, Eatable { ... }')],
 ['Small, role-based interfaces.', 'No empty/throwing implementations.', 'Clients see only what they need.'], ['Splitting into one-method interfaces for everything.']))

# D
T_.append(T('dip', S, '5️⃣', 'D: Dependency Inversion', 'Depend on abstractions, not concretions; high-level policy should not depend on low-level detail.',
 [('Statement', 'High-level modules and low-level modules both depend on an abstraction. The abstraction is owned by the high-level side.', 'A lamp depends on the wall socket standard, not on a particular power plant.'),
  ('Smell', 'new MySqlDatabase() inside business logic. Hard to test and swap.'),
  ('Refactor', 'Define an interface (Database). Business class receives it through constructor (dependency injection).'),
  ('DIP vs DI', 'DIP is the principle; Dependency Injection is a technique to supply the dependency. Frameworks (Spring) do the wiring.')],
 [D('Invert the arrow', [('H', 130, 60, 'OrderService', ['new MySqlDb()'], 190), ('L', 130, 250, 'MySqlDb', None, 150), ('I', 420, 60, '<<interface>> Db', ['+ save()'], 190), ('L2', 420, 250, 'MySqlDb', None, 150), ('M', 600, 160, 'FakeDb (test)', None, 130)],
   [('H', 'L', 'depends on', False), ('H', 'I', 'depends on', False), ('L2', 'I', 'implements', True), ('M', 'I', 'implements', True)],
   [('Bad: high-level OrderService depends on the concrete MySqlDb.', 'H:error L:error', 'H-L:error'), ('Introduce the Db interface.', 'I:new'), ('OrderService now depends only on Db.', 'H:found', 'H-I:active H-L:dim'), ('MySqlDb implements Db: the arrow is inverted.', 'L2:found', 'L2-I:active'), ('Tests inject a FakeDb with no code change.', 'M:new', 'M-I:active')], vb=(700, 330))],
 [E('Dependency injection', java='// Bad\nclass OrderService {\n    private MySqlDb db = new MySqlDb();\n}\n// Good\ninterface Db { void save(Order o); }\nclass OrderService {\n    private final Db db;\n    OrderService(Db db) { this.db = db; }   // injected\n}\nnew OrderService(new MySqlDb());\nnew OrderService(o -> {});   // test fake', py='class OrderService:\n    def __init__(self, db): self.db = db')],
 ['Depend on interfaces.', 'Inject dependencies via constructor.', 'Enables testing and swapping.'], ['Interfaces for everything, even stable classes with one implementation.']))

# DRY KISS YAGNI
T_.append(T('dry-kiss-yagni', S, '✂️', 'DRY, KISS, YAGNI', 'Three habits that keep code small, simple and honest.',
 [('DRY: Don\'t Repeat Yourself', 'Every piece of knowledge should live in one place. Duplicate logic means you must fix bugs in many places. Extract a method or class.', 'One recipe card, not ten copies.'),
  ('KISS: Keep It Simple', 'Prefer the simplest design that works. Clever code is hard to read and debug. Do not use a pattern where an if will do.'),
  ('YAGNI: You Aren\'t Gonna Need It', 'Build only what today\'s requirements need. Speculative features and abstractions cost time and rarely match the future.'),
  ('Tension', 'DRY can go too far: two similar-looking things that change for different reasons should not share code (wrong abstraction is costlier than duplication).')],
 [TB('Principle quick scan', [
   ('Each principle fights a different smell.', [('Principles', ['Principle', 'Smell it fixes', 'Action'], [['DRY', 'copy-pasted code', 'extract method/class'], ['KISS', 'over-engineering', 'simplify, delete'], ['YAGNI', 'unused features', 'build later when needed']], {})]),
   ('DRY: one source of truth.', [('Principles', ['Principle', 'Smell it fixes', 'Action'], [['DRY', 'copy-pasted code', 'extract method/class'], ['KISS', 'over-engineering', 'simplify, delete'], ['YAGNI', 'unused features', 'build later when needed']], {0: 'found'})]),
   ('KISS: simplest thing that works.', [('Principles', ['Principle', 'Smell it fixes', 'Action'], [['DRY', 'copy-pasted code', 'extract method/class'], ['KISS', 'over-engineering', 'simplify, delete'], ['YAGNI', 'unused features', 'build later when needed']], {1: 'found'})]),
   ('YAGNI: do not build for imaginary futures.', [('Principles', ['Principle', 'Smell it fixes', 'Action'], [['DRY', 'copy-pasted code', 'extract method/class'], ['KISS', 'over-engineering', 'simplify, delete'], ['YAGNI', 'unused features', 'build later when needed']], {2: 'found'})])])],
 [E('DRY refactor', java='// Repeated\ndouble a = price * 1.2;   // tax in 5 places\ndouble b = cost  * 1.2;\n// DRY\nstatic final double TAX = 1.2;\nstatic double withTax(double x) { return x * TAX; }')],
 ['DRY = single source of truth.', 'KISS = simplest working design.', 'YAGNI = no speculative features.'], ['Merging code that only looks alike.']))

save('40-solid.json', T_)
