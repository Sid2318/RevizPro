import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
S = 'Four Pillars'
T_ = []

enc = ['class Account {', '    private double balance;', '    public void deposit(double amt) {', '        if (amt <= 0) throw new IllegalArgumentException("bad amount");', '        balance += amt;', '    }', '    public double getBalance() { return balance; }', '}', 'Account a = new Account();', 'a.deposit(50);', 'a.deposit(-5);']
T_.append(T('encapsulation', S, '💊', 'Encapsulation', 'Hide the data, expose safe methods, and protect the object\'s invariants.',
 [('Definition', 'Bundle data and the methods that use it in one class, and hide the data behind private fields. Outsiders use public methods only.', 'A capsule pill: the medicine is inside, you swallow the shell.'),
  ('Getters and setters', 'Accessors give controlled read/write access. A setter can validate; a getter can return a copy or computed value. Do not add them blindly: every setter weakens control.'),
  ('Invariants', 'An invariant is a rule that must always hold (balance >= 0). Because only the class modifies its fields, it can guarantee the rule at every method boundary.'),
  ('Benefits', 'Internals can change (store cents as long) without breaking callers. Bugs have fewer places to hide.')],
 [C('Guarding an invariant', enc, [
   ('Account a = new', {'a.balance': 0.0}, None, 'New account, balance 0.'),
   ('a.deposit(50);', {'amt': 50}, None, 'Call goes through the public method.'),
   ('if (amt <= 0)', {'amt': 50}, None, 'Validation: 50 is fine.'),
   ('balance += amt;', {'balance': 50.0}, None, 'Private field updated safely.'),
   ('a.deposit(-5);', {'amt': -5}, None, 'Now an invalid call.'),
   ('if (amt <= 0)', {'amt': -5}, 'IllegalArgumentException: bad amount', 'Rejected: balance stays 50. The invariant survives.')]),
  D('Capsule around the data', [('C', 140, 80, 'Client', None, 110), ('P', 400, 80, 'Account (public)', ['+ deposit()', '+ getBalance()'], 190), ('V', 400, 250, 'Account (private)', ['- balance'], 190)],
   [('C', 'P', 'calls', False), ('P', 'V', 'guards', False), ('C', 'V', 'blocked', True)],
   [('Clients see only the public part.', 'C:active P:active'), ('Direct access to the private data is blocked.', 'V:error C:error', 'C-V:error'), ('Public methods validate, then touch the data.', 'P:found V:found', 'P-V:active')])],
 [E('Encapsulated class', java='class Temperature {\n    private double celsius;\n    public void setCelsius(double c) {\n        if (c < -273.15) throw new IllegalArgumentException();\n        celsius = c;\n    }\n    public double getFahrenheit() { return celsius * 9 / 5 + 32; }\n}', cpp='class Temperature {\n    double celsius;\npublic:\n    void setCelsius(double c) { if (c < -273.15) throw invalid_argument("low"); celsius = c; }\n    double fahrenheit() const { return celsius * 9 / 5 + 32; }\n};', py='class Temperature:\n    def __init__(self): self._c = 0\n    @property\n    def celsius(self): return self._c\n    @celsius.setter\n    def celsius(self, v):\n        if v < -273.15: raise ValueError\n        self._c = v')],
 ['Private data + public behaviour.', 'Methods enforce invariants.', 'Expose behaviour, not raw fields.'], ['Generating a getter and setter for every field: that is just public fields with extra steps.']))

T_.append(T('abstraction', S, '🎭', 'Abstraction: Abstract Classes & Interfaces', 'Show what an object does, hide how it does it.',
 [('Idea', 'Abstraction exposes essential operations and hides details. Callers depend on "what", not "how".', 'A car pedal: you know it speeds up the car, not how fuel is injected.'),
  ('Abstract class', 'Cannot be instantiated. May hold fields, constructors, concrete and abstract methods. Subclasses fill in the abstract parts. A class extends only one.'),
  ('Interface', 'A pure contract of method signatures. A class can implement many. Since Java 8, default methods give optional shared behaviour and static methods give helpers.'),
  ('Choosing', 'Use an abstract class for a family sharing state and partial code ("is-a"). Use an interface for a capability that unrelated classes can offer ("can-do").')],
 [D('Abstract class and interface', [('I', 120, 50, '<<interface>> Drawable', ['+ draw()', '+ default describe()'], 220), ('S', 420, 50, '<<abstract>> Shape', ['# name', '+ area() abstract', '+ info()'], 220), ('C', 120, 250, 'Icon', ['+ draw()'], 130), ('Ci', 420, 250, 'Circle', ['- r', '+ area()', '+ draw()'], 150)],
   [('C', 'I', 'implements', True), ('Ci', 'I', 'implements', True), ('Ci', 'S', 'extends', False)],
   [('Two kinds of abstraction.', 'I:active S:active'), ('Drawable is a contract; any class may implement it.', 'I:found', ''), ('Icon implements only the contract.', 'C:new', 'C-I:active'), ('Circle extends Shape (shared state, one parent) and implements Drawable.', 'Ci:new', 'Ci-S:active Ci-I:active'), ('Code depending on Shape or Drawable never needs to know Circle.', 'Ci:done S:done I:done')])],
 [E('Abstract class + interface with default method', java='interface Drawable {\n    void draw();\n    default void describe() { System.out.println("I can be drawn"); }\n}\nabstract class Shape {\n    protected String name;\n    Shape(String n) { name = n; }\n    abstract double area();\n    void info() { System.out.println(name + " " + area()); }\n}\nclass Circle extends Shape implements Drawable {\n    double r;\n    Circle(double r) { super("circle"); this.r = r; }\n    double area() { return Math.PI * r * r; }\n    public void draw() { System.out.println("O"); }\n}', cpp='class Shape {\npublic:\n    virtual double area() const = 0;   // pure virtual => abstract\n    virtual ~Shape() = default;\n};', py='from abc import ABC, abstractmethod\nclass Shape(ABC):\n    @abstractmethod\n    def area(self): ...')],
 ['Abstract = incomplete class; interface = contract.', 'A class extends one class but implements many interfaces.', 'Default methods add behaviour to interfaces without breaking implementers.'], ['Creating a deep abstract hierarchy where an interface would do.']))

T_.append(T('inheritance', S, '🧬', 'Inheritance', 'A subclass reuses and extends a parent class: single, multilevel and hierarchical.',
 [('Is-a relationship', 'class Dog extends Animal means a Dog IS an Animal. It inherits non-private fields and methods, and can add or override.', 'A child inherits eye colour from a parent but adds its own skills.'),
  ('Shapes of hierarchy', 'Single: B extends A. Multilevel: C extends B extends A. Hierarchical: B and C both extend A. Java allows one parent class; multiple inheritance of classes is not allowed.'),
  ('Constructor order', 'Parent constructors run first (top down), then the child. super(...) selects the parent constructor; otherwise super() is inserted.'),
  ('Use with care', 'Inheritance couples the child tightly to the parent. Only use it for true is-a relationships; otherwise prefer composition.')],
 [D('Hierarchy shapes', [('A', 320, 40, 'Animal', ['+ eat()'], 150), ('M', 150, 150, 'Mammal', ['+ walk()'], 150), ('B', 490, 150, 'Bird', ['+ fly()'], 150), ('D', 150, 270, 'Dog', ['+ bark()'], 150), ('Ca', 490, 270, 'Cat', None, 150)],
   [('M', 'A', 'extends', False), ('B', 'A', 'extends', False), ('D', 'M', 'extends', False), ('Ca', 'M', 'extends', False)],
   [('Animal is the root (base) class.', 'A:active'), ('Single inheritance: Mammal extends Animal.', 'M:new', 'M-A:active'), ('Hierarchical: Bird also extends Animal.', 'B:new', 'B-A:active'), ('Multilevel: Dog extends Mammal extends Animal. Dog has eat, walk, bark.', 'D:found M:visited A:visited', 'D-M:active M-A:active'), ('Cat also reuses everything above it.', 'Ca:new', 'Ca-M:active')]),
  C('Constructor order', ['class A { A() { System.out.println("A"); } }', 'class B extends A { B() { System.out.println("B"); } }', 'class C extends B { C() { System.out.println("C"); } }', 'new C();'], [
   ('new C();', {}, None, 'C() starts; its first action is an implicit super().'),
   ('class B extends A { B()', {}, None, 'B() starts; it also calls super() first.'),
   ('class A { A()', {}, 'A', 'A() has no parent (besides Object); runs its body first.'),
   ('class B extends A { B()', {}, 'B', 'Then B body.'),
   ('class C extends B { C()', {}, 'C', 'Finally C body: output A B C.')])],
 [E('Multilevel inheritance', java='class Animal { void eat() { System.out.println("eat"); } }\nclass Mammal extends Animal { void walk() { System.out.println("walk"); } }\nclass Dog extends Mammal { void bark() { System.out.println("woof"); } }\nDog d = new Dog();\nd.eat(); d.walk(); d.bark();', cpp='class Animal { public: void eat() {} };\nclass Mammal : public Animal { public: void walk() {} };\nclass Dog : public Mammal { public: void bark() {} };', py='class Animal:\n    def eat(self): print("eat")\nclass Mammal(Animal):\n    def walk(self): print("walk")\nclass Dog(Mammal):\n    def bark(self): print("woof")')],
 ['Inheritance models is-a and reuses code.', 'Parent constructor runs first.', 'Java: single class inheritance, many interfaces.'], ['Inheriting just to reuse code when the relationship is not is-a (a Stack is not a Vector).']))

T_.append(T('diamond-problem', S, '💎', 'Diamond Problem (Java vs C++)', 'When one class inherits the same member from two paths, which one wins?',
 [('The problem', 'D inherits from B and C, which both inherit from A. If B and C both override A.foo(), D.foo() is ambiguous. In C++ with plain inheritance D even holds two copies of A.', 'Two parents give conflicting house rules.'),
  ('C++ solution', 'Virtual inheritance (class B : virtual public A) makes B and C share one A subobject. Ambiguous overrides must be resolved in D explicitly.'),
  ('Java solution', 'Classes cannot have multiple parents, so no state diamond. For interfaces with conflicting default methods, the class must override and may pick one with B.super.foo().'),
  ('Python', 'Multiple inheritance is allowed; the MRO (C3 linearisation) gives a deterministic order, and super() follows it.')],
 [D('The diamond', [('A', 320, 40, 'A', ['+ foo()'], 140), ('B', 150, 150, 'B', ['+ foo()'], 140), ('C', 490, 150, 'C', ['+ foo()'], 140), ('D', 320, 270, 'D', ['+ foo() ???'], 160)],
   [('B', 'A', '', False), ('C', 'A', '', False), ('D', 'B', '', False), ('D', 'C', '', False)],
   [('A is the shared grandparent.', 'A:active'), ('B and C each override foo().', 'B:visited C:visited', 'B-A:active C-A:active'), ('D inherits both: which foo()? Ambiguous.', 'D:error', 'D-B:error D-C:error'), ('Java: D must override and choose, e.g. B.super.foo() (interfaces) - classes cannot do this at all.', 'D:found B:found', 'D-B:active'), ('C++: virtual inheritance shares one A; D overrides foo() to resolve.', 'D:done A:done')])],
 [E('Resolving in Java and C++', java='interface B { default void foo() { System.out.println("B"); } }\ninterface C { default void foo() { System.out.println("C"); } }\nclass D implements B, C {\n    public void foo() { B.super.foo(); }  // must resolve\n}', cpp='struct A { int x; virtual void foo() {} };\nstruct B : virtual A { void foo() override {} };\nstruct C : virtual A { void foo() override {} };\nstruct D : B, C { void foo() override { B::foo(); } };  // one shared A', py='class A:\n    def foo(self): print("A")\nclass B(A):\n    def foo(self): print("B"); super().foo()\nclass C(A):\n    def foo(self): print("C"); super().foo()\nclass D(B, C): pass\nD().foo()  # B C A  (MRO)')],
 ['Diamond = ambiguity from two inheritance paths.', 'Java dodges it for classes; interface defaults must be resolved manually.', 'C++ uses virtual inheritance.'], ['Forgetting the virtual keyword in C++ and getting two copies of A.']))

poly = ['class Calc {', '    int add(int a, int b) { return a + b; }', '    double add(double a, double b) { return a + b; }', '}', 'class Animal { String sound() { return "..."; } }', 'class Dog extends Animal { String sound() { return "Woof"; } }', 'Calc c = new Calc();', 'System.out.println(c.add(1, 2));', 'System.out.println(c.add(1.5, 2));', 'Animal a = new Dog();', 'System.out.println(a.sound());']
T_.append(T('polymorphism', S, '🦎', 'Polymorphism: Overloading vs Overriding', 'One name, many forms: chosen at compile time (overload) or run time (override).',
 [('Compile-time (overloading)', 'Same method name, different parameter lists in one class. The compiler picks the version from the argument types. Return type alone does not distinguish.', 'A "print" button that handles photos or documents.'),
  ('Run-time (overriding)', 'A subclass redefines an inherited method with the same signature. The JVM chooses the version from the actual object type, not the variable type.'),
  ('Rules', 'Overriding: same name and parameters, return type same or narrower, access not weaker, cannot override static/final/private. Use @Override so the compiler checks you.'),
  ('Why it matters', 'You can write code against Animal and it works for every present and future subclass. That is the basis of most design patterns.')],
 [C('Overload vs override', poly, [
   ('Calc c = new Calc();', {}, None, 'Create a Calc.'),
   ('c.add(1, 2)', {'arg types': 'int,int'}, None, 'Compiler chooses add(int,int) from the argument types.'),
   ('int add(int a, int b)', {'a': 1, 'b': 2}, '3', 'Result 3.'),
   ('c.add(1.5, 2)', {'arg types': 'double,int'}, None, '1.5 is a double; 2 widens to double: add(double,double).'),
   ('double add(double a, double b)', {'a': 1.5, 'b': 2.0}, '3.5', 'Result 3.5.'),
   ('Animal a = new Dog();', {'static type': 'Animal', 'runtime type': 'Dog'}, None, 'Variable type Animal, object type Dog.'),
   ('a.sound()', {'static type': 'Animal', 'runtime type': 'Dog'}, None, 'The JVM looks at the actual object.'),
   ('String sound() { return "Woof"', {}, 'Woof', 'Dog.sound() runs: overriding resolved at run time.')])],
 [E('Overriding with output', java='class Animal { void speak() { System.out.println("..."); } }\nclass Dog extends Animal { @Override void speak() { System.out.println("Woof"); } }\nclass Cat extends Animal { @Override void speak() { System.out.println("Meow"); } }\nAnimal[] zoo = { new Dog(), new Cat(), new Animal() };\nfor (Animal a : zoo) a.speak();   // Woof Meow ...', cpp='struct Animal { virtual void speak() { cout << "..."; } };\nstruct Dog : Animal { void speak() override { cout << "Woof"; } };\nAnimal* a = new Dog(); a->speak();  // Woof (needs virtual)', py='class Animal:\n    def speak(self): print("...")\nclass Dog(Animal):\n    def speak(self): print("Woof")\nfor a in [Dog(), Animal()]: a.speak()')],
 ['Overloading = compile time; overriding = run time.', 'Dispatch uses the object\'s real type.', 'Always add @Override.'], ['Thinking you overrode a method but changed the parameter type: that is an overload.']))

T_.append(T('dynamic-dispatch', S, '📞', 'Dynamic Dispatch & vtable', 'How the runtime finds the right overridden method.',
 [('Virtual method table', 'Each class has a table of method addresses. Each object stores a hidden pointer to its class table. A virtual call follows the object -> table -> slot.', 'A phone book per class; the object knows which book is its own.'),
  ('Slots stay the same', 'A subclass copies its parent table, then replaces slots for overridden methods and appends new ones. So slot 0 always means sound(), whatever the class.'),
  ('Cost', 'One extra pointer hop per call: tiny. Java methods are virtual by default (final/private/static are not). C++ needs the virtual keyword.'),
  ('Static vs dynamic', 'Overloads are resolved by the compiler using the declared types. Overrides are resolved at run time using the actual type.')],
 [D('Dispatch via vtable: a.sound()', [('a', 80, 60, 'Animal a', ['-> Dog object'], 120), ('O', 80, 220, 'Dog object', ['vptr', 'name = "Rex"'], 130), ('VD', 340, 220, 'Dog vtable', ['0: Dog.sound', '1: Animal.eat'], 170), ('VA', 340, 60, 'Animal vtable', ['0: Animal.sound', '1: Animal.eat'], 170), ('M1', 560, 220, 'Dog.sound()', ['"Woof"'], 130)],
   [('a', 'O', 'ref', False), ('O', 'VD', 'vptr', False), ('VD', 'M1', 'slot 0', False)],
   [('Animal a = new Dog(); the variable type is Animal, the object is Dog.', 'a:active O:active', 'a-O:active'), ('a.sound() compiles to: call slot 0 of the object\'s table.', 'a:current'), ('Follow the hidden pointer from the object to its class table.', 'VD:active O:active', 'O-VD:active'), ('Dog table slot 0 was replaced by Dog.sound (Animal table says Animal.sound).', 'VD:found VA:dim', ''), ('Jump to Dog.sound(): prints Woof.', 'M1:done VD:done', 'VD-M1:active')], vb=(680, 300))],
 [E('Same call, different targets', java='Animal x = new Dog();\nAnimal y = new Cat();\nSystem.out.println(x.sound());  // Woof\nSystem.out.println(y.sound());  // Meow', cpp='struct Animal { virtual string sound() { return "..."; } };\nstruct Dog : Animal { string sound() override { return "Woof"; } };\nAnimal* x = new Dog;\ncout << x->sound();   // Woof; without virtual => "..."')],
 ['vtable: object -> class table -> method slot.', 'Overriding replaces slots.', 'C++: no virtual means static binding.'], ['Calling an overridden method from a C++ constructor expecting the child version.']))

cast = ['class Animal { }', 'class Dog extends Animal { void bark() { System.out.println("Woof"); } }', 'class Cat extends Animal { }', 'Animal a = new Dog();', 'Dog d = (Dog) a;', 'd.bark();', 'Animal b = new Cat();', 'if (b instanceof Dog) { ((Dog) b).bark(); }', 'Dog bad = (Dog) b;']
T_.append(T('casting', S, '🔀', 'Upcasting & Downcasting', 'Treat a subclass object as its parent (safe) or back as the child (checked).',
 [('Upcasting', 'Assigning a Dog to an Animal variable. Always safe and implicit. You can then call only Animal members, but overridden methods still run Dog code.'),
  ('Downcasting', 'Converting an Animal reference back to Dog needs an explicit cast. It is checked at run time: if the object is not really a Dog you get ClassCastException.'),
  ('instanceof', 'Test the real type before downcasting. Java 16+ allows if (b instanceof Dog d) { d.bark(); }.'),
  ('Design smell', 'Lots of instanceof chains mean polymorphism is missing. Prefer a virtual method or visitor.')],
 [C('Cast trace', cast, [
   ('Animal a = new Dog();', {'a': 'Dog object (typed Animal)'}, None, 'Implicit upcast.'),
   ('Dog d = (Dog) a;', {'a': 'Dog', 'd': 'Dog'}, None, 'Explicit downcast; the JVM checks the object really is a Dog: OK.'),
   ('d.bark();', {}, 'Woof', 'Dog methods are available through d.'),
   ('Animal b = new Cat();', {'b': 'Cat object (typed Animal)'}, None, 'Another upcast.'),
   ('b instanceof Dog', {'b instanceof Dog': False}, None, 'Check is false, so the body is skipped.'),
   ('Dog bad = (Dog) b;', {'b': 'Cat'}, 'ClassCastException: Cat cannot be cast to Dog', 'Unchecked downcast fails at run time.')])],
 [E('Safe downcast', java='void handle(Animal a) {\n    if (a instanceof Dog d) {   // pattern matching\n        d.bark();\n    }\n}', cpp='Animal* a = new Cat;\nDog* d = dynamic_cast<Dog*>(a);   // nullptr if not a Dog\nif (d) d->bark();')],
 ['Upcast is implicit and safe; downcast is explicit and checked.', 'Use instanceof first.', 'Prefer polymorphism over casts.'], ['Downcasting without checking, causing ClassCastException.']))

save('20-pillars.json', T_)
