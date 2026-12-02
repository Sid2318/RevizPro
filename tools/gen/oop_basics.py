import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
S = 'Basics'
T_ = []

# 1 procedural vs OOP
T_.append(T('procedural-vs-oop', S, '🧭', 'Procedural vs OOP', 'Why we bundle data and behaviour into objects instead of passing raw data to loose functions.',
 [('Procedural style', 'Data and functions live apart. Functions take data in, change it, and give it back. Works well for small scripts, but any function can touch any data.', 'A pile of tools and a pile of parts on one big table.'),
  ('Object-oriented style', 'Data (fields) and the functions that work on it (methods) are packed into one unit called an object. Outsiders talk to the object through its methods only.', 'A coffee machine: you press buttons, you never touch the boiler.'),
  ('Why OOP helps', 'Code maps to real-world things, so it is easier to read. Changes stay local. Pieces can be reused and swapped. Large teams can work on separate classes.'),
  ('Trade-offs', 'OOP adds structure and a bit of overhead. For tiny scripts or pure data pipelines, plain functions can be simpler. Good design is about picking the right tool.')],
 [D('Procedural vs OOP structure', [('P', 130, 60, 'Procedural', ['data: balance', 'withdraw(balance)', 'deposit(balance)', 'report(balance)'], 200), ('O', 480, 60, 'Object: Account', ['- balance', '+ withdraw()', '+ deposit()', '+ report()'], 200), ('F1', 70, 250, 'any function', None, 110), ('F2', 200, 250, 'any function', None, 110), ('M', 480, 250, 'client code', None, 120)],
   [('F1', 'P', 'reads/writes', False), ('F2', 'P', 'reads/writes', False), ('M', 'O', 'calls methods', False)],
   [('Two ways to model a bank account.', 'P:active O:active'), ('Procedural: data is exposed; every function can change it directly.', 'P:error F1:error F2:error', 'F1-P:error F2-P:error'), ('OOP: data is hidden inside; only methods change it.', 'O:found M:current', 'M-O:active'), ('Result: OOP keeps rules (e.g. no negative balance) in one place.', 'O:done')])],
 [E('Same task, two styles', java='// Procedural\nstatic double withdraw(double balance, double amt) {\n    return balance - amt;   // nothing stops a negative result\n}\n\n// OOP\nclass Account {\n    private double balance;\n    void withdraw(double amt) {\n        if (amt > balance) throw new IllegalArgumentException("Insufficient funds");\n        balance -= amt;\n    }\n}', explain='The class guards its own data. The procedural function cannot.')],
 ['OOP = data + behaviour in one unit.', 'Hiding data lets a class protect its own rules.', 'Not every problem needs OOP.'], ['Thinking OOP just means using the class keyword.']))

# 2 classes & objects
T_.append(T('classes-objects', S, '📦', 'Classes & Objects', 'A class is a blueprint; an object is a real thing built from it and stored on the heap.',
 [('Class = blueprint', 'A class describes fields (state) and methods (behaviour). It uses no memory per instance by itself.', 'An architect plan for a house.'),
  ('Object = instance', 'new Dog() builds one object on the heap. Each object has its own copy of the fields.', 'The actual house built from the plan.'),
  ('Reference variables', 'A variable like Dog d holds a reference (an address), not the object. Copying the variable copies the address, so two names point to one object (aliasing).'),
  ('Identity vs state', 'Two objects can hold equal data yet be different objects. == compares references; equals() compares content when defined.')],
 [D('Creating objects and aliasing', [('d1', 90, 60, 'Stack: d1', None, 110), ('d2', 90, 150, 'Stack: d2', None, 110), ('d3', 90, 260, 'Stack: d3', None, 110), ('O1', 400, 90, 'Heap: Dog#1', ['name = "Rex"', 'age = 3'], 190), ('O2', 400, 260, 'Heap: Dog#2', ['name = "Bo"', 'age = 1'], 190)],
   [('d1', 'O1', '', False), ('d2', 'O1', '', False), ('d3', 'O2', '', False)],
   [('Code: Dog d1 = new Dog("Rex", 3); Nothing exists yet in memory.', ''), ('new builds Dog#1 on the heap and d1 gets its address.', 'O1:new d1:new', 'd1-O1:active'), ('Dog d2 = d1; copies the reference. d2 and d1 now alias one object.', 'd2:active O1:active', 'd2-O1:active'), ('d2.age = 4 changes the same object, so d1.age is 4 as well.', 'O1:swap d1:current d2:current'), ('Dog d3 = new Dog("Bo", 1); makes a second, separate object.', 'O2:new d3:new', 'd3-O2:active'), ('d1 == d3 is false: different references, different objects.', 'O1:found O2:found')])],
 [E('Class and objects', java='class Dog {\n    String name; int age;\n    Dog(String n, int a) { name = n; age = a; }\n}\nDog d1 = new Dog("Rex", 3);\nDog d2 = d1;        // alias\nd2.age = 4;\nSystem.out.println(d1.age);  // 4\nDog d3 = new Dog("Bo", 1);\nSystem.out.println(d1 == d3); // false', cpp='class Dog { public: string name; int age; };\nDog* d1 = new Dog{"Rex", 3};\nDog* d2 = d1;   // pointer alias\nd2->age = 4;\ncout << d1->age;  // 4\ndelete d1;', py='class Dog:\n    def __init__(self, n, a):\n        self.name, self.age = n, a\nd1 = Dog("Rex", 3)\nd2 = d1\nd2.age = 4\nprint(d1.age)  # 4\nprint(d1 is Dog("Bo", 1))  # False')],
 ['Class = type definition; object = runtime instance.', 'Variables hold references; assignment copies the reference.', '== compares identity, equals() compares content.'], ['Believing Dog d2 = d1 makes a copy of the object.']))

# 3 constructors
ctor_lines = ['class Point {', '    int x, y;', '    Point() { this(0, 0); }', '    Point(int x, int y) {', '        this.x = x;', '        this.y = y;', '    }', '    Point(Point o) { this(o.x, o.y); }', '}', 'Point a = new Point();', 'Point b = new Point(3, 4);', 'Point c = new Point(b);']
T_.append(T('constructors', S, '🏗️', 'Constructors', 'Special methods that set up a new object: default, parameterized, copy and chained.',
 [('What a constructor does', 'It has the class name, no return type, and runs once when new is used. Its job is to put the object in a valid starting state.'),
  ('Default and parameterized', 'If you write none, the compiler gives a no-argument default constructor. As soon as you write any constructor, that free default disappears. Parameterized ones take values to set fields.'),
  ('Copy constructor', 'Takes another object of the same class and copies its fields. Java has no automatic one; C++ does (shallow). Write your own for deep copies.'),
  ('Chaining with this(...)', 'One constructor can call another with this(...) as its first statement, so setup logic lives in one place. super(...) calls the parent constructor.', 'Short forms funnel into the full form, like filling the one master form.')],
 [C('Constructor chaining trace', ctor_lines, [
   ('Point a = new Point();', {}, None, 'new Point() with no args picks the no-arg constructor.'),
   ('this(0, 0)', {}, None, 'It chains to the (int,int) constructor with 0,0.'),
   ('this.x = x', {'this.x': 0, 'this.y': None}, None, 'this.x is set. The parameter x shadows the field, so this. is needed.'),
   ('this.y = y', {'this.x': 0, 'this.y': 0}, None, 'Fields set; object a is (0,0).'),
   ('Point b = new Point(3, 4);', {'a': '(0,0)'}, None, 'Direct call to the full constructor.'),
   ('this.y = y', {'a': '(0,0)', 'b': '(3,4)'}, None, 'b is (3,4).'),
   ('Point c = new Point(b);', {'a': '(0,0)', 'b': '(3,4)'}, None, 'Copy constructor picked because the argument is a Point.'),
   ('this(o.x, o.y)', {'o': 'b'}, None, 'It chains to the full constructor, using b\'s values.'),
   ('this.y = y', {'a': '(0,0)', 'b': '(3,4)', 'c': '(3,4)'}, None, 'c is a separate object with equal values.')])],
 [E('Constructors in three languages', java='class Point {\n    int x, y;\n    Point() { this(0, 0); }\n    Point(int x, int y) { this.x = x; this.y = y; }\n    Point(Point o) { this(o.x, o.y); }\n}', cpp='class Point {\npublic:\n    int x, y;\n    Point() : Point(0, 0) {}              // delegating\n    Point(int x, int y) : x(x), y(y) {}  // init list\n    Point(const Point& o) : x(o.x), y(o.y) {}\n};', py='class Point:\n    def __init__(self, x=0, y=0):\n        self.x, self.y = x, y\n    @classmethod\n    def copy(cls, o):\n        return cls(o.x, o.y)')],
 ['Constructors set a valid initial state.', 'Use this(...) to avoid duplicated setup code.', 'Writing any constructor removes the implicit default one.'], ['Forgetting this. when a parameter has the same name as a field: x = x does nothing useful.']))

# 4 static vs instance
st_lines = ['class Counter {', '    static int total = 0;', '    int mine = 0;', '    void hit() { mine++; total++; }', '    static int getTotal() { return total; }', '}', 'Counter a = new Counter();', 'Counter b = new Counter();', 'a.hit();', 'a.hit();', 'b.hit();', 'System.out.println(a.mine + " " + b.mine + " " + Counter.getTotal());']
T_.append(T('static-vs-instance', S, '🔢', 'Static vs Instance Members', 'Instance members belong to each object; static members belong to the class and are shared.',
 [('Instance members', 'Every object gets its own copy of instance fields. Instance methods work on that object through this.'),
  ('Static members', 'Exactly one copy exists per class, created when the class loads. Call them with the class name: Counter.getTotal().', 'Instance = your own phone number. Static = the company switchboard.'),
  ('Rules', 'A static method has no this, so it cannot use instance members directly. An instance method can use both. Static methods cannot be overridden (only hidden).'),
  ('Good uses', 'Constants, utility methods (Math.max), counters, factory methods. Avoid mutable static state: it is global state and hurts testing.')],
 [C('Static counter vs instance counter', st_lines, [
   ('static int total', {'Counter.total': 0}, None, 'Class loads: one shared total = 0.'),
   ('Counter a = new Counter();', {'Counter.total': 0, 'a.mine': 0}, None, 'a has its own mine.'),
   ('Counter b = new Counter();', {'Counter.total': 0, 'a.mine': 0, 'b.mine': 0}, None, 'b has its own mine too.'),
   ('a.hit();', {'Counter.total': 1, 'a.mine': 1, 'b.mine': 0}, None, 'a.mine and shared total both rise.'),
   ('a.hit();', {'Counter.total': 2, 'a.mine': 2, 'b.mine': 0}, None, 'Second hit on a.'),
   ('b.hit();', {'Counter.total': 3, 'a.mine': 2, 'b.mine': 1}, None, 'b.hit() raises b.mine and the same shared total.'),
   ('System.out.println', {'Counter.total': 3, 'a.mine': 2, 'b.mine': 1}, '2 1 3', 'Per-object values differ; total is shared.')])],
 [E('Static utility and counter', java='class IdGen {\n    private static int next = 1;\n    final int id;\n    IdGen() { id = next++; }\n}\nnew IdGen(); new IdGen();\nSystem.out.println(new IdGen().id); // 3', cpp='class IdGen {\n    static inline int next = 1;\npublic:\n    int id;\n    IdGen() : id(next++) {}\n};', py='class IdGen:\n    next = 1\n    def __init__(self):\n        self.id = IdGen.next\n        IdGen.next += 1')],
 ['Static = one per class; instance = one per object.', 'Static methods have no this.', 'Prefer constants over mutable static state.'], ['Calling an instance method from main without creating an object.']))

# 5 this / super
ts_lines = ['class Animal {', '    String name = "animal";', '    Animal(String n) { System.out.println("Animal ctor"); name = n; }', '    void speak() { System.out.println("..."); }', '}', 'class Dog extends Animal {', '    String name = "dog-field";', '    Dog(String n) {', '        super(n);', '        System.out.println("Dog ctor");', '    }', '    void speak() {', '        super.speak();', '        System.out.println(this.name + "/" + super.name);', '    }', '}', 'new Dog("Rex").speak();']
T_.append(T('this-super', S, '👆', 'this and super Keywords', 'this means the current object; super reaches the parent part of that same object.',
 [('this', 'Refers to the object whose method is running. Use it to tell a field from a same-named parameter, to chain constructors, or to pass the current object along.'),
  ('super', 'Refers to the parent class part of the current object. super(...) calls a parent constructor; super.method() calls the parent version of an overridden method.', 'this = "me". super = "my parent side".'),
  ('Rules', 'this(...) or super(...) must be the first statement in a constructor. If you write neither, the compiler inserts super(). Neither works in static context.'),
  ('Field hiding', 'A subclass field with the same name hides the parent one; both exist. Fields are not polymorphic, methods are.')],
 [C('Trace of this/super', ts_lines, [
   ('new Dog("Rex")', {}, None, 'Creating a Dog. Its constructor starts.'),
   ('super(n);', {'n': 'Rex'}, None, 'First, the parent constructor runs.'),
   ('Animal(String n)', {'n': 'Rex'}, 'Animal ctor', 'Parent prints, then sets Animal.name = Rex.'),
   ('System.out.println("Dog ctor")', {}, 'Dog ctor', 'Back in Dog: child setup runs after the parent.'),
   ('void speak() {', {}, None, '.speak() starts in Dog.'),
   ('super.speak();', {}, '...', 'super.speak() runs the Animal version.'),
   ('this.name + "/" + super.name', {'this.name': 'dog-field', 'super.name': 'Rex'}, 'dog-field/Rex', 'Two different fields: Dog.name hides Animal.name.')])],
 [E('this vs super', java='class Animal { void speak() { System.out.println("..."); } }\nclass Dog extends Animal {\n    void speak() {\n        super.speak();\n        System.out.println("Woof");\n    }\n}', cpp='class Dog : public Animal {\npublic:\n    void speak() override {\n        Animal::speak();   // C++ has no super\n        cout << "Woof";\n    }\n};', py='class Dog(Animal):\n    def speak(self):\n        super().speak()\n        print("Woof")')],
 ['this = current object; super = parent view of it.', 'Parent constructor always runs before the child body.', 'C++ uses Base::method(); Python uses super().'], ['Putting statements before super(...).']))

# 6 access modifiers
T_.append(T('access-modifiers', S, '🔐', 'Access Modifiers', 'private, default, protected and public decide who can see a member.',
 [('Why they exist', 'They enforce encapsulation: expose a small, stable surface and hide the rest so internals can change safely.', 'A house: public = front door, private = bedroom.'),
  ('The four levels (Java)', 'private: same class only. default (no keyword): same package. protected: same package plus subclasses. public: everyone.'),
  ('Rule of thumb', 'Start with the most restrictive level and widen only when needed. Fields are almost always private.'),
  ('Other languages', 'C++ has private/protected/public (default private in class). Python uses naming convention: _x (internal), __x (name-mangled).')],
 [TB('Visibility matrix (Java)', [
   ('Rows are modifiers; columns say who can access.', [('Access', ['Modifier', 'Class', 'Package', 'Subclass', 'World'], [['private', 'yes', 'no', 'no', 'no'], ['default', 'yes', 'yes', 'no', 'no'], ['protected', 'yes', 'yes', 'yes', 'no'], ['public', 'yes', 'yes', 'yes', 'yes']], {})]),
   ('private is the tightest.', [('Access', ['Modifier', 'Class', 'Package', 'Subclass', 'World'], [['private', 'yes', 'no', 'no', 'no'], ['default', 'yes', 'yes', 'no', 'no'], ['protected', 'yes', 'yes', 'yes', 'no'], ['public', 'yes', 'yes', 'yes', 'yes']], {0: 'error'})]),
   ('protected opens to subclasses, even in other packages.', [('Access', ['Modifier', 'Class', 'Package', 'Subclass', 'World'], [['private', 'yes', 'no', 'no', 'no'], ['default', 'yes', 'yes', 'no', 'no'], ['protected', 'yes', 'yes', 'yes', 'no'], ['public', 'yes', 'yes', 'yes', 'yes']], {2: 'active'})]),
   ('public is open to all: keep it for the real API.', [('Access', ['Modifier', 'Class', 'Package', 'Subclass', 'World'], [['private', 'yes', 'no', 'no', 'no'], ['default', 'yes', 'yes', 'no', 'no'], ['protected', 'yes', 'yes', 'yes', 'no'], ['public', 'yes', 'yes', 'yes', 'yes']], {3: 'found'})])])],
 [E('Modifiers in a class', java='public class Account {\n    private double balance;      // hidden\n    int branchCode;              // package\n    protected void audit() {}    // subclasses\n    public double getBalance() { return balance; }\n}\n// other class: acct.balance -> compile error', py='class Account:\n    def __init__(self):\n        self._cache = 1     # internal by convention\n        self.__balance = 0  # mangled to _Account__balance')],
 ['Default to private.', 'protected = package + subclasses in Java.', 'Public surface = your promise to users.'], ['Making fields public for convenience.']))

# 7 stack vs heap
T_.append(T('stack-vs-heap', S, '🥞', 'Memory: Stack vs Heap', 'Local variables and call frames live on the stack; objects live on the heap.',
 [('The stack', 'Each method call pushes a frame holding its locals and parameters. When the method returns, the frame pops. Fast, automatic, small.', 'A stack of plates: add and remove from the top.'),
  ('The heap', 'All objects created by new live here. Shared by the whole program, managed by the garbage collector (Java) or by you (C++).'),
  ('References link them', 'A local reference variable sits on the stack and points to an object on the heap. Primitives (int) sit directly in the frame.'),
  ('Typical errors', 'StackOverflowError: too deep recursion fills the stack. OutOfMemoryError: heap is full of reachable objects.')],
 [D('Stack and heap during main()', [('F1', 100, 50, 'main frame', ['int n = 5', 'Box b -> ref'], 170), ('F2', 100, 200, 'grow() frame', ['Box x -> ref', 'int k = 2'], 170), ('H1', 450, 70, 'Heap: Box', ['size = 5'], 150), ('H2', 450, 250, 'Heap: int[]', ['[1, 2, 3]'], 150)],
   [('F1', 'H1', 'b', False), ('F2', 'H1', 'x', False)],
   [('main starts: frame pushed with primitive n and a reference b.', 'F1:active'), ('new Box(5) creates an object on the heap; b points to it.', 'H1:new F1:active', 'F1-H1:active'), ('main calls grow(b): new frame on top of the stack.', 'F2:new'), ('grow gets a copy of the reference: x and b point to the same Box.', 'F2:active H1:active', 'F2-H1:active'), ('grow returns: its frame pops, its locals vanish. The Box stays because b still points to it.', 'F2:remove H1:found', 'F1-H1:active')])],
 [E('Where things live', java='void main() {\n    int n = 5;              // stack\n    Box b = new Box(5);     // b on stack, Box on heap\n    int[] arr = {1, 2, 3};  // arr on stack, array on heap\n}', cpp='void f() {\n    int n = 5;            // stack\n    Box* p = new Box(5);  // pointer on stack, Box on heap\n    Box q(5);             // whole object on stack\n    delete p;\n}')],
 ['Stack = frames and locals; heap = objects.', 'References live on the stack, objects on the heap.', 'Stack frames vanish on return automatically.'], ['Saying "objects are on the stack" in Java: they are always on the heap.']))

# 8 GC
T_.append(T('garbage-collection', S, '🗑️', 'Garbage Collection', 'The runtime frees heap objects that nothing can reach any more.',
 [('Reachability', 'An object is alive if a chain of references leads to it from a GC root (local variables, static fields, active threads). Unreachable objects are garbage.'),
  ('Mark and sweep', 'The collector marks everything reachable from the roots, then sweeps (frees) the unmarked objects. Modern collectors also compact and use generations.', 'Tidying a room: keep what you still use, bin the rest.'),
  ('Generations', 'Most objects die young. Java splits the heap into young and old areas and collects the young one often and cheaply.'),
  ('What you control', 'You cannot force GC (System.gc() is a hint). Set references to null or let them go out of scope. Memory leaks happen when you keep references you no longer need, such as in a static list.')],
 [D('Mark and sweep', [('R', 90, 60, 'Root: a', None, 100), ('A', 300, 60, 'Obj A', None, 90), ('B', 500, 60, 'Obj B', None, 90), ('C', 300, 200, 'Obj C', None, 90), ('D', 500, 200, 'Obj D', None, 90), ('X', 90, 300, 'Root: b=null', None, 140)],
   [('R', 'A', '', False), ('A', 'B', '', False), ('C', 'D', '', False), ('D', 'C', '', False)],
   [('Heap holds A,B (reachable from root a) and C,D (a cycle with no root).', 'R:active'), ('Mark phase: follow root -> A.', 'A:visited', 'R-A:active'), ('Mark continues A -> B. Both are marked alive.', 'A:visited B:visited', 'A-B:active'), ('C and D point to each other but no root reaches them: unmarked.', 'C:error D:error A:visited B:visited'), ('Sweep: C and D are freed. Cycles do not keep garbage alive in tracing GCs.', 'C:remove D:remove A:done B:done R:done')])],
 [E('Becoming garbage', java='Node a = new Node("A");\nNode b = new Node("B");\na.next = b;\nb = null;      // B still reachable through a.next\na = null;      // now neither A nor B is reachable -> collectable', py='import gc\nclass Node: pass\na = Node()\ndel a      # refcount 0 -> freed; gc.collect() handles cycles')],
 ['Reachable = alive; unreachable = collectable.', 'Java GC is automatic; C++ needs delete or smart pointers.', 'Leaks come from forgotten references.'], ['Assuming finalize() or System.gc() run at a predictable time.']))

# 9 lifecycle
T_.append(T('object-lifecycle', S, '🔄', 'Object Lifecycle', 'From class loading to creation, use, unreachability and collection.',
 [('Load and allocate', 'The first use of a class loads it and initialises statics. new then allocates heap space with default values (0, null, false).'),
  ('Construct', 'Constructors run from the top parent down to the child. Field initialisers and init blocks run before the constructor body.'),
  ('Use', 'Methods run, state changes, references are passed around. The object stays alive while reachable.'),
  ('End of life', 'When the last reference disappears the object becomes eligible for collection and its memory is reclaimed. In C++ the destructor runs at scope exit or delete; in Java prefer try-with-resources (AutoCloseable) for cleanup.')],
 [D('Lifecycle states', [('L', 90, 60, 'Class loaded', None, 120), ('A', 280, 60, 'Allocated', ['fields = defaults'], 120), ('C', 470, 60, 'Constructed', None, 120), ('U', 470, 200, 'In use', None, 120), ('G', 280, 200, 'Unreachable', None, 120), ('F', 90, 200, 'Freed', None, 120)],
   [('L', 'A', 'new', False), ('A', 'C', 'ctor', False), ('C', 'U', '', False), ('U', 'G', 'refs gone', False), ('G', 'F', 'GC', False)],
   [('Step 1: the class is loaded; statics initialised.', 'L:active'), ('new: heap memory reserved, fields get default values.', 'A:active', 'L-A:active'), ('Constructor runs: parent first, then child.', 'C:active', 'A-C:active'), ('Object is used while some reference reaches it.', 'U:found', 'C-U:active'), ('Last reference dropped: eligible for GC.', 'G:error', 'U-G:active'), ('GC reclaims the memory.', 'F:done', 'G-F:active')])],
 [E('Lifecycle with cleanup', java='try (Connection c = new Connection()) {  // constructed\n    c.send("hi");                          // in use\n}                                          // close() called automatically\n// c unreachable now -> GC later', cpp='{\n    File f("a.txt");   // ctor\n    f.write("hi");\n}                      // dtor runs here (RAII)')],
 ['Parent constructors run before child ones.', 'Java: GC frees memory, not external resources: close them.', 'C++ RAII ties cleanup to scope.'], ['Relying on finalizers to close files.']))

# 10 pass by value
pv_lines = ['static void change(Dog d, int n) {', '    n = 99;', '    d.name = "Max";', '    d = new Dog("Zed");', '    System.out.println(d.name + " " + n);', '}', 'Dog rex = new Dog("Rex");', 'int num = 1;', 'change(rex, num);', 'System.out.println(rex.name + " " + num);']
T_.append(T('pass-by-value', S, '📬', 'Pass by Value with References', 'Java always copies the argument; for objects the copy is of the reference, not the object.',
 [('Primitives', 'The method gets a copy of the number. Changing it inside never affects the caller.'),
  ('Object references', 'The method gets a copy of the reference. Both point to the same object, so changing the object\'s fields is visible to the caller.', 'You photocopy a house address: visitors reach the same house.'),
  ('Reassigning the parameter', 'Setting d = new Dog() only changes the local copy of the address. The caller\'s variable still points to the old object.'),
  ('Other languages', 'C++ offers true pass-by-reference (T&). Python passes object references the same way as Java (call by sharing). C# has ref/out.')],
 [C('Trace: what changes?', pv_lines, [
   ('Dog rex', {'rex': '->Dog#1{Rex}'}, None, 'rex references Dog#1.'),
   ('int num = 1;', {'rex': '->Dog#1{Rex}', 'num': 1}, None, 'num is a primitive.'),
   ('change(rex, num);', {'rex': '->Dog#1{Rex}', 'num': 1}, None, 'Call: copies of both values are made.'),
   ('n = 99;', {'d': '->Dog#1{Rex}', 'n': 99, 'num': 1}, None, 'Only the copy n changes.'),
   ('d.name = "Max";', {'d': '->Dog#1{Max}', 'n': 99}, None, 'd follows the same address: Dog#1 itself is modified.'),
   ('d = new Dog("Zed");', {'d': '->Dog#2{Zed}', 'rex': '->Dog#1{Max}'}, None, 'd now points to a brand-new object. rex is unaffected.'),
   ('System.out.println(d.name', {'d': '->Dog#2{Zed}', 'n': 99}, 'Zed 99', 'Prints the local view.'),
   ('System.out.println(rex.name', {'rex': '->Dog#1{Max}', 'num': 1}, 'Max 1', 'Back in the caller: name changed, num unchanged, rex not redirected.')])],
 [E('Swap that does not work', java='static void swap(int[] a, int[] b) {\n    int[] t = a; a = b; b = t;   // only swaps local copies\n}\nint[] x = {1}, y = {2};\nswap(x, y);\nSystem.out.println(x[0]);  // 1', cpp='void swap(int& a, int& b) { int t = a; a = b; b = t; }  // real references work', explain='In Java you can mutate through a reference but never re-point the caller variable.')],
 ['Java is always pass-by-value.', 'Mutating a passed object is visible to the caller.', 'Reassigning the parameter is not.'], ['Saying Java passes objects by reference.']))

save('10-basics.json', T_)
