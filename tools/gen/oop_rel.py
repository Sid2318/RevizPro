import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
S = 'Relationships & Core Features'
T_ = []

def rel(id, emoji, title, summ, concepts, a, b, label, dashed, note_rel, code, kind_expl, extra_steps=None):
    nodes = [('A', 150, 150, a[0], a[1], 190), ('B', 490, 150, b[0], b[1], 190)]
    steps = [('Two classes in a model.', 'A:active B:active'), ('The relationship: ' + note_rel, 'A:found B:found', 'A-B:active')]
    steps += (extra_steps or [])
    return T(id, S, emoji, title, summ, concepts,
      [D(title + ' in UML', nodes, [('A', 'B', label, dashed)], steps, vb=(640, 300))],
      [E(title + ' in code', java=code, explain=kind_expl)], [note_rel, kind_expl][:2] + ['UML arrow: ' + label])

T_.append(rel('association', '🤝', 'Association', 'A general "uses / knows" link between two independent classes.',
 [('Meaning', 'Object A holds a reference to object B (or both know each other). Neither owns the other.', 'A teacher and a student know each other.'),
  ('Direction and multiplicity', 'Can be one-way or two-way, with counts such as 1, 0..1, 1..*. A Student has many Courses and a Course has many Students.'),
  ('In code', 'Usually a field of the other type, set from outside through a constructor or setter.'),
  ('UML', 'Plain solid line, optional arrow for navigability.')],
 ('Teacher', ['- name']), ('Student', ['- name']), 'teaches 1..*', False, 'Teacher keeps references to students but they live independently.',
 'class Student { String name; }\nclass Teacher {\n    List<Student> students = new ArrayList<>();\n    void enroll(Student s) { students.add(s); }\n}', 'Both can exist without the other.'))

T_.append(rel('aggregation', '🧺', 'Aggregation', 'A weak "has-a": the whole holds parts that can live on their own.',
 [('Meaning', 'Whole-part relationship where the part can exist without the whole and can be shared.', 'A team and its players: disband the team, players remain.'),
  ('Lifetime', 'Parts are created outside and passed in. Destroying the whole does not destroy the parts.'),
  ('In code', 'A field set via constructor/setter from an existing object.'),
  ('UML', 'Solid line with an empty (hollow) diamond at the whole.')],
 ('Team', ['- players']), ('Player', ['- name']), 'has 1..* (hollow diamond)', False, 'Team aggregates Players; players outlive the team.',
 'class Team {\n    private final List<Player> players;\n    Team(List<Player> players) { this.players = players; }  // created elsewhere\n}', 'Parts passed in from outside.',
 [('If the Team object is deleted, Player objects keep existing.', 'B:done A:remove')]))

T_.append(rel('composition', '🧩', 'Composition', 'A strong "has-a": the whole owns and creates its parts, which die with it.',
 [('Meaning', 'The part cannot exist without the whole and belongs to exactly one whole.', 'A house and its rooms: demolish the house, rooms are gone.'),
  ('Lifetime', 'The whole creates the parts (new inside the constructor) and nothing else holds them.'),
  ('In code', 'Private final field initialised internally. In C++, a member object by value is composition.'),
  ('UML', 'Solid line with a filled (black) diamond at the whole.')],
 ('House', ['- rooms']), ('Room', ['- area']), 'owns 1..* (filled diamond)', False, 'House creates and owns its Rooms.',
 'class House {\n    private final List<Room> rooms = new ArrayList<>();\n    House() { rooms.add(new Room(20)); rooms.add(new Room(12)); }\n}', 'Parts are created inside and die with the whole.',
 [('When House is destroyed, its Rooms go too.', 'A:remove B:remove')]))

T_.append(rel('dependency', '🔌', 'Dependency', 'A temporary "uses" link: a class needs another only inside a method.',
 [('Meaning', 'Class A uses class B as a parameter, local variable or return value, but does not keep it as a field.', 'You depend on a taxi for one ride.'),
  ('Weakest link', 'If B changes, A may break, but the link lasts only during the call.'),
  ('In code', 'Method parameter, local variable, static call, or created inside a method.'),
  ('UML', 'Dashed line with an open arrow from A to B.')],
 ('Report', ['+ print(Printer p)']), ('Printer', ['+ send(text)']), '<<use>>', True, 'Report uses a Printer only during print().',
 'class Report {\n    void print(Printer p) {   // dependency\n        p.send("data");\n    }\n}', 'No field is stored.'))

T_.append(rel('realization', '📝', 'Realization (Implements)', 'A class promises to fulfil an interface contract.',
 [('Meaning', 'A class realizes (implements) an interface by providing bodies for all of its methods.', 'A driving licence exam: pass it and you realise the "Driver" contract.'),
  ('Benefit', 'Callers depend on the interface; any implementation can be swapped in.'),
  ('In code', 'implements in Java, pure virtual base class in C++, ABC/Protocol in Python.'),
  ('UML', 'Dashed line with a hollow triangle pointing to the interface. (Generalisation = same triangle with a solid line.)')],
 ('Circle', ['+ draw()']), ('<<interface>> Shape', ['+ draw()']), 'implements (hollow triangle)', True, 'Circle realizes Shape.',
 'interface Shape { void draw(); }\nclass Circle implements Shape {\n    public void draw() { System.out.println("O"); }\n}', 'The contract is in the interface.'))

# composition vs inheritance
T_.append(T('composition-vs-inheritance', S, '⚖️', 'Composition vs Inheritance', 'Prefer "has-a" over "is-a" when you only want to reuse behaviour.',
 [('is-a', 'Inheritance fixes the relationship at compile time and exposes the parent\'s whole interface. A change in the parent can break every child (fragile base class).'),
  ('has-a', 'Composition holds a helper object and forwards calls. You can change the helper at run time and combine behaviours freely.', 'LEGO bricks instead of a carved statue.'),
  ('Rule', 'Use inheritance only for a true substitutable is-a. Use composition for reuse. "Favour composition over inheritance."'),
  ('Example', 'Instead of FlyingDuck, SwimmingDuck, FlyingSwimmingDuck, give Duck a FlyBehavior and SwimBehavior.')],
 [D('Inheritance explosion becomes composition', [('D', 320, 40, 'Duck', None, 140), ('F', 100, 150, 'FlyingDuck', None, 140), ('S', 320, 150, 'SwimDuck', None, 140), ('FS', 540, 150, 'FlySwimDuck', None, 140), ('D2', 100, 290, 'Duck (new)', ['- fly: FlyBehavior'], 160), ('FB', 330, 290, '<<interface>> FlyBehavior', None, 180), ('FW', 560, 290, 'FlyWings', None, 120)],
   [('F', 'D', 'extends', False), ('S', 'D', 'extends', False), ('FS', 'D', 'extends', False), ('D2', 'FB', 'has-a', False), ('FW', 'FB', 'implements', True)],
   [('Inheritance: one subclass for every combination.', 'F:error S:error FS:error', 'F-D:error S-D:error FS-D:error'), ('Combinations grow exponentially; behaviour is frozen at compile time.', 'D:error'), ('Composition: Duck holds a FlyBehavior.', 'D2:new FB:new', 'D2-FB:active'), ('Plug in any behaviour, even swap at run time.', 'FW:new D2:found', 'FW-FB:active')], vb=(680, 340))],
 [E('Duck with composition', java='interface FlyBehavior { void fly(); }\nclass FlyWings implements FlyBehavior { public void fly() { System.out.println("flap"); } }\nclass NoFly implements FlyBehavior { public void fly() { } }\nclass Duck {\n    private FlyBehavior fly;\n    Duck(FlyBehavior f) { fly = f; }\n    void setFly(FlyBehavior f) { fly = f; }\n    void performFly() { fly.fly(); }\n}')],
 ['Inheritance = is-a; composition = has-a.', 'Composition is more flexible and less coupled.', 'Inherit only when substitutable.'], ['Using inheritance only to reuse a few methods.']))

# coupling & cohesion
T_.append(T('coupling-cohesion', S, '🔗', 'Coupling & Cohesion', 'Aim for low coupling between classes and high cohesion inside each class.',
 [('Coupling', 'How much one class depends on the details of another. Tight coupling: change one, break many. Loose coupling: depend on interfaces.', 'Wired-in lamp vs plug-in lamp.'),
  ('Cohesion', 'How closely a class\'s members belong together. High cohesion: one clear purpose. Low cohesion: a "Utils" dumping ground.'),
  ('How to improve', 'Hide internals, depend on interfaces, inject dependencies, split big classes by responsibility.'),
  ('Rule', 'Good design = high cohesion + low coupling. They often rise together.')],
 [D('Tight to loose coupling', [('O', 100, 60, 'OrderService', ['uses MySqlDb directly'], 190), ('M', 100, 240, 'MySqlDb', None, 150), ('I', 400, 60, '<<interface>> Repo', None, 190), ('M2', 400, 240, 'MySqlRepo', None, 150), ('P', 590, 150, 'MemRepo', None, 100)],
   [('O', 'M', 'new', False), ('O', 'I', 'uses', False), ('M2', 'I', 'implements', True), ('P', 'I', 'implements', True)],
   [('Tight: OrderService creates MySqlDb itself.', 'O:error M:error', 'O-M:error'), ('Switching DB means editing OrderService.', 'O:error'), ('Loose: depend on the Repo interface.', 'I:new O:active', 'O-I:active'), ('Any implementation plugs in, even a test double.', 'M2:found P:found', 'M2-I:active P-I:active')], vb=(680, 300))],
 [E('Decoupled via interface', java='interface Repo { void save(Order o); }\nclass OrderService {\n    private final Repo repo;\n    OrderService(Repo repo) { this.repo = repo; }   // injected\n    void place(Order o) { repo.save(o); }\n}')],
 ['Low coupling + high cohesion.', 'Depend on abstractions.', 'One class, one clear purpose.'], ['A giant Utils class: low cohesion.']))

# law of demeter
T_.append(T('law-of-demeter', S, '🗣️', 'Law of Demeter', 'Talk only to your immediate friends: avoid long call chains.',
 [('The rule', 'A method should only call methods on: this, its parameters, objects it creates, and its direct fields. Not on objects returned by those calls.', 'Tell the waiter your order; do not walk into the kitchen.'),
  ('Smell', 'a.getB().getC().doIt() exposes the structure of B and C. If they change, a breaks.'),
  ('Fix', 'Add a delegating method: a.doIt() calls b.doIt(). Tell, do not ask.'),
  ('Caveat', 'Fluent builders and streams are fine; they return the same type. Do not create hundreds of trivial wrappers.')],
 [D('Reaching through objects', [('C', 80, 60, 'Customer', None, 120), ('W', 270, 60, 'Wallet', None, 120), ('M', 460, 60, 'Money', None, 120), ('S', 80, 220, 'Shop', None, 120)],
   [('C', 'W', '', False), ('W', 'M', '', False), ('S', 'C', 'getWallet().getMoney()', False)],
   [('Violation: Shop reaches into Customer, then Wallet, then Money.', 'S:error', 'S-C:error'), ('Shop now knows internals of three classes.', 'C:error W:error M:error'), ('Better: customer.pay(amount). Customer handles its own wallet.', 'S:found C:found', 'S-C:active'), ('Internals can change freely.', 'W:dim M:dim')], vb=(600, 300))],
 [E('Train wreck vs tell-dont-ask', java='// Bad\nshop.charge(customer.getWallet().getMoney().getAmount());\n\n// Good\nclass Customer {\n    private Wallet wallet;\n    void pay(int amt) { wallet.spend(amt); }\n}\ncustomer.pay(50);')],
 ['Only talk to direct friends.', 'Avoid a.getB().getC().x().', 'Tell, do not ask.'], ['Over-wrapping everything into delegating methods.']))

# immutability
imm = ['final class Money {', '    private final int cents;', '    Money(int c) { cents = c; }', '    Money plus(int c) { return new Money(cents + c); }', '    int cents() { return cents; }', '}', 'Money a = new Money(100);', 'Money b = a.plus(50);', 'System.out.println(a.cents() + " " + b.cents());']
T_.append(T('immutability', S, '🧊', 'Immutability', 'Objects that never change after construction are simple and thread-safe.',
 [('Definition', 'An immutable object\'s state is fixed at creation. Changes produce a new object. String, Integer and LocalDate work this way.', 'A printed photo: to change it, print a new one.'),
  ('How to build one', 'Make the class final, fields private final, no setters, defensive copies of mutable inputs and outputs.'),
  ('Benefits', 'Thread-safe without locks, safe as map keys, easy to reason about, cacheable.'),
  ('Cost', 'Each change allocates a new object. For heavy edits use a builder (StringBuilder).')],
 [C('Immutable Money', imm, [
   ('Money a = new Money(100);', {'a.cents': 100}, None, 'a created.'),
   ('Money b = a.plus(50);', {'a.cents': 100}, None, 'plus() does not modify a.'),
   ('return new Money', {'a.cents': 100, 'new.cents': 150}, None, 'It returns a brand-new object.'),
   ('System.out.println', {'a': 100, 'b': 150}, '100 150', 'a is unchanged; b holds the new value.')])],
 [E('Defensive copy', java='final class Schedule {\n    private final List<String> days;\n    Schedule(List<String> d) { days = List.copyOf(d); }   // copy in\n    List<String> days() { return days; }                  // already unmodifiable\n}', py='from dataclasses import dataclass\n@dataclass(frozen=True)\nclass Point:\n    x: int\n    y: int')],
 ['Final class, private final fields, no setters.', 'Copy mutable inputs.', 'Immutable = thread-safe.'], ['A final field holding a mutable list is not fully immutable.']))

# equals / hashCode
eq = ['class P {', '    int x;', '    P(int x) { this.x = x; }', '    @Override public boolean equals(Object o) {', '        return o instanceof P p && p.x == x;', '    }', '    @Override public int hashCode() { return Integer.hashCode(x); }', '}', 'Set<P> s = new HashSet<>();', 's.add(new P(5));', 'System.out.println(s.contains(new P(5)));']
T_.append(T('equals-hashcode', S, '🟰', 'equals / hashCode Contract', 'Equal objects must have equal hash codes, or hash collections break.',
 [('== vs equals', '== compares references (identity). equals() compares logical content. The default equals is ==, so override it for value classes.'),
  ('The contract', 'Reflexive, symmetric, transitive, consistent. And: if a.equals(b) then a.hashCode() == b.hashCode(). The reverse need not hold.', 'Same ID card = same person, and the card number must match.'),
  ('How HashSet works', 'It computes hashCode to pick a bucket, then uses equals inside the bucket. If you override equals but not hashCode, equal objects land in different buckets and contains() fails.'),
  ('Tips', 'Use the same fields in both. Use Objects.hash(...) / Objects.equals. Use records for automatic implementations. Do not use mutable fields in hashCode of keys.')],
 [C('HashSet with and without hashCode', eq, [
   ('Set<P> s', {'buckets': '[]'}, None, 'Empty set.'),
   ('s.add(new P(5));', {'hash': 5, 'bucket': 5}, None, 'hashCode = 5: stored in bucket 5.'),
   ('s.contains(new P(5))', {'hash of new P(5)': 5}, None, 'A different object with x=5. hashCode again 5: look in bucket 5.'),
   ('p.x == x', {'equals': True}, 'true', 'equals says same content: found. Without the hashCode override the default (identity-based) hash would differ and this would print false.')]),
  TB('Contract table', [('Rules for equals and hashCode.', [('Rule', ['Case', 'equals', 'hashCode', 'Legal?'], [['same content', 'true', 'same', 'yes'], ['same content', 'true', 'different', 'NO (breaks HashMap)'], ['different content', 'false', 'same (collision)', 'yes'], ['different content', 'false', 'different', 'yes']], {})]), ('The red row is the common bug.', [('Rule', ['Case', 'equals', 'hashCode', 'Legal?'], [['same content', 'true', 'same', 'yes'], ['same content', 'true', 'different', 'NO (breaks HashMap)'], ['different content', 'false', 'same (collision)', 'yes'], ['different content', 'false', 'different', 'yes']], {1: 'error'})])])],
 [E('Proper implementation', java='@Override public boolean equals(Object o) {\n    if (this == o) return true;\n    if (!(o instanceof Point p)) return false;\n    return x == p.x && y == p.y;\n}\n@Override public int hashCode() { return Objects.hash(x, y); }', py='class P:\n    def __eq__(self, o): return isinstance(o, P) and self.x == o.x\n    def __hash__(self): return hash(self.x)')],
 ['Override both or neither.', 'Equal => same hash.', 'Records generate them for you.'], ['Overriding equals(P) instead of equals(Object): it is an overload.']))

# toString
T_.append(T('tostring', S, '🏷️', 'toString', 'Give objects a readable text form for logs and debugging.',
 [('Default', 'Object.toString() prints ClassName@hexHash, which is rarely useful.'),
  ('Override', 'Return a concise, informative string with key fields. It is called automatically in string concatenation and println.', 'A name tag on an object.'),
  ('Good practice', 'Include all important state, never secrets, never call expensive code, and keep the format stable if parsed.'),
  ('Other languages', 'Python: __str__ (users) and __repr__ (developers). C++: operator<<.')],
 [C('Printing an object', ['class Dog {', '    String name = "Rex";', '    public String toString() { return "Dog(" + name + ")"; }', '}', 'Dog d = new Dog();', 'System.out.println(d);', 'System.out.println("pet: " + d);'], [
   ('Dog d = new Dog();', {'d': 'Dog#1'}, None, 'Object created.'),
   ('System.out.println(d);', {}, None, 'println calls String.valueOf(d), which calls d.toString().'),
   ('public String toString()', {}, 'Dog(Rex)', 'Our override runs.'),
   ('"pet: " + d', {}, 'pet: Dog(Rex)', 'Concatenation also calls toString() implicitly.')])],
 [E('toString in three languages', java='@Override public String toString() { return "Dog(" + name + ")"; }', cpp='friend ostream& operator<<(ostream& o, const Dog& d) { return o << "Dog(" << d.name << ")"; }', py='def __repr__(self): return f"Dog({self.name})"')],
 ['Override toString for debugging.', 'It is called implicitly.', 'Never include passwords.'], ['Infinite recursion when two objects print each other.']))

# cloning
T_.append(T('cloning', S, '🐑', 'Cloning: Shallow vs Deep Copy', 'A shallow copy shares inner objects; a deep copy duplicates them too.',
 [('Shallow copy', 'Copies the fields of the object. Primitive fields are copied; reference fields copy the address, so original and copy share the same inner objects.'),
  ('Deep copy', 'Recursively copies every referenced object, so the two graphs are fully independent.', 'Photocopying a binder: shallow = copy only the cover page that points to the shared pages; deep = copy every page.'),
  ('How in Java', 'Object.clone() is shallow and awkward (Cloneable). Prefer a copy constructor or copy factory: new Person(other).'),
  ('When it matters', 'Mutating a shared inner object through the copy changes the original too. Immutable fields are safe to share.')],
 [D('Shallow vs deep copy', [('O', 100, 50, 'orig: Person', ['name = "Ann"', 'address -> ref'], 170), ('A', 100, 230, 'Address', ['city = "Rome"'], 150), ('S', 330, 50, 'shallow: Person', ['name = "Ann"', 'address -> ref'], 170), ('Dp', 560, 50, 'deep: Person', ['name = "Ann"', 'address -> ref'], 170), ('A2', 560, 230, 'Address (copy)', ['city = "Rome"'], 150)],
   [('O', 'A', '', False), ('S', 'A', '', False), ('Dp', 'A2', '', False)],
   [('Original Person points to one Address.', 'O:active A:active', 'O-A:active'), ('Shallow copy: new Person, SAME Address.', 'S:new A:found', 'S-A:active'), ('shallow.address.city = "Oslo" also changes the original.', 'A:swap O:error S:error'), ('Deep copy: new Person AND a new Address.', 'Dp:new A2:new', 'Dp-A2:active'), ('Changing the deep copy\'s address leaves the original alone.', 'A2:swap Dp:found O:done')], vb=(700, 320))],
 [E('Copy constructor deep copy', java='class Address { String city; Address(Address a) { city = a.city; } }\nclass Person {\n    String name; Address address;\n    Person(Person p) {            // deep copy\n        name = p.name;             // String immutable: share OK\n        address = new Address(p.address);\n    }\n}', py='import copy\nb = copy.copy(a)      # shallow\nc = copy.deepcopy(a)  # deep')],
 ['Shallow shares inner objects; deep duplicates them.', 'Prefer copy constructors over clone().', 'Immutable parts can be shared.'], ['Assuming clone() or arr.clone() is deep for nested arrays.']))

# generics
T_.append(T('generics', S, '🧪', 'Generics / Templates Basics', 'Write one class or method that works for many types, checked at compile time.',
 [('Problem', 'Without generics a List holds Object, so you cast on the way out and errors appear at run time.'),
  ('Type parameters', 'class Box<T> uses T as a placeholder. Box<String> and Box<Integer> are checked by the compiler. No casts needed.', 'A labelled storage box: the label says what may go in.'),
  ('Bounds and wildcards', '<T extends Comparable<T>> restricts T. ? extends Number reads, ? super Integer writes. Generics are invariant: List<Dog> is not a List<Animal>.'),
  ('Implementation', 'Java erases types at run time (type erasure), so no new T(). C++ templates generate code per type at compile time. Python is duck typed.')],
 [C('Generic Box', ['class Box<T> {', '    private T item;', '    void set(T t) { item = t; }', '    T get() { return item; }', '}', 'Box<String> b = new Box<>();', 'b.set("hi");', 'String s = b.get();', 'b.set(42);'], [
   ('Box<String> b', {'T': 'String'}, None, 'T is bound to String.'),
   ('b.set("hi");', {'item': 'hi'}, None, 'Accepts a String.'),
   ('String s = b.get();', {'s': 'hi'}, None, 'No cast needed.'),
   ('b.set(42);', {}, 'COMPILE ERROR: int cannot be converted to String', 'The bug is caught before the program runs.')])],
 [E('Generic method with bound', java='static <T extends Comparable<T>> T max(T a, T b) {\n    return a.compareTo(b) >= 0 ? a : b;\n}\nSystem.out.println(max(3, 7));      // 7\nSystem.out.println(max("a", "b"));  // b', cpp='template <typename T>\nT maxOf(T a, T b) { return a > b ? a : b; }', py='from typing import TypeVar\nT = TypeVar("T")\ndef first(xs: list[T]) -> T: return xs[0]')],
 ['Generics give compile-time type safety.', 'T extends X bounds a type.', 'List<Dog> is not List<Animal>.'], ['Using raw types (List without <>).']))

# exceptions
ex = ['class InsufficientFunds extends Exception {', '    InsufficientFunds(String m) { super(m); }', '}', 'static int test(int x) {', '    try {', '        if (x < 0) throw new IllegalArgumentException("neg");', '        System.out.println("ok");', '        return 1;', '    } catch (IllegalArgumentException e) {', '        System.out.println("caught " + e.getMessage());', '        return 2;', '    } finally {', '        System.out.println("finally");', '    }', '}', 'System.out.println(test(-1));']
T_.append(T('exceptions', S, '🚨', 'Exception Handling Basics', 'try, catch, finally and custom exceptions separate error handling from normal logic.',
 [('Why', 'Errors travel up the call stack until someone handles them, instead of cluttering every return value.'),
  ('try / catch / finally', 'try holds risky code. catch handles a specific type. finally always runs (even after return), ideal for cleanup. try-with-resources closes AutoCloseable resources for you.'),
  ('Checked vs unchecked', 'Checked (extends Exception) must be caught or declared with throws. Unchecked (RuntimeException, Error) need not be. Use unchecked for programming errors, checked for recoverable conditions.'),
  ('Custom exceptions', 'Extend Exception or RuntimeException, add a clear message and optionally fields. Catch the most specific type first; never swallow an exception silently.')],
 [C('try/catch/finally flow', ex, [
   ('System.out.println(test(-1))', {'x': -1}, None, 'Call test(-1).'),
   ('try {', {'x': -1}, None, 'Enter the try block.'),
   ('if (x < 0)', {'x': -1}, None, 'Condition true: throw.'),
   ('catch (IllegalArgumentException e)', {'e': 'neg'}, None, 'Control jumps to the matching catch. "ok" is skipped.'),
   ('System.out.println("caught "', {'e': 'neg'}, 'caught neg', 'Handler runs.'),
   ('return 2;', {'pending return': 2}, None, 'return value 2 is remembered.'),
   ('System.out.println("finally")', {'pending return': 2}, 'finally', 'finally runs before the method really returns.'),
   ('System.out.println(test(-1))', {'result': 2}, '2', 'Caller prints 2.')])],
 [E('Custom checked exception', java='class InsufficientFunds extends Exception {\n    InsufficientFunds(String m) { super(m); }\n}\nvoid withdraw(int amt) throws InsufficientFunds {\n    if (amt > balance) throw new InsufficientFunds("need " + (amt - balance));\n    balance -= amt;\n}\ntry { acct.withdraw(500); }\ncatch (InsufficientFunds e) { System.out.println(e.getMessage()); }', cpp='try { throw runtime_error("bad"); }\ncatch (const exception& e) { cout << e.what(); }', py='class InsufficientFunds(Exception): pass\ntry:\n    raise InsufficientFunds("need 50")\nexcept InsufficientFunds as e:\n    print(e)\nfinally:\n    print("done")')],
 ['finally always runs.', 'Catch specific exceptions first.', 'Checked must be declared or caught.'], ['Empty catch blocks.', 'Returning inside finally: it hides exceptions.']))

# interface vs abstract table
T_.append(T('interface-vs-abstract', S, '🆚', 'Interfaces vs Abstract Classes', 'Pick the right abstraction tool with a side-by-side comparison.',
 [('Interface', 'Capability contract. No instance state. Many per class. Default/static methods allowed.'),
  ('Abstract class', 'Partial implementation with state and constructors. One per class. Any access modifiers.'),
  ('Rule of thumb', 'If unrelated classes should share a capability: interface. If related classes share state or code: abstract class. Often use both: interface + abstract skeleton (List + AbstractList).'),
  ('Python/C++', 'Python has ABC and Protocol; C++ uses classes with pure virtual methods for both.')],
 [TB('Interface vs abstract class', [
   ('Compare the two.', [('Comparison', ['Feature', 'Interface', 'Abstract class'], [['Instance fields', 'No (constants only)', 'Yes'], ['Constructors', 'No', 'Yes'], ['Multiple inheritance', 'Yes (implements many)', 'No (extends one)'], ['Method bodies', 'default / static only', 'Any'], ['Access modifiers', 'public (private helpers)', 'Any'], ['Typical meaning', 'can-do', 'is-a']], {})]),
   ('Fields and constructors are the key difference.', [('Comparison', ['Feature', 'Interface', 'Abstract class'], [['Instance fields', 'No (constants only)', 'Yes'], ['Constructors', 'No', 'Yes'], ['Multiple inheritance', 'Yes (implements many)', 'No (extends one)'], ['Method bodies', 'default / static only', 'Any'], ['Access modifiers', 'public (private helpers)', 'Any'], ['Typical meaning', 'can-do', 'is-a']], {0: 'active', 1: 'active'})]),
   ('Multiple inheritance is the other: only interfaces allow it.', [('Comparison', ['Feature', 'Interface', 'Abstract class'], [['Instance fields', 'No (constants only)', 'Yes'], ['Constructors', 'No', 'Yes'], ['Multiple inheritance', 'Yes (implements many)', 'No (extends one)'], ['Method bodies', 'default / static only', 'Any'], ['Access modifiers', 'public (private helpers)', 'Any'], ['Typical meaning', 'can-do', 'is-a']], {2: 'found'})])])],
 [E('Both together', java='interface Flyer { void fly(); }\nabstract class Bird {\n    protected String name;\n    Bird(String n) { name = n; }\n    abstract void sing();\n}\nclass Sparrow extends Bird implements Flyer {\n    Sparrow() { super("sparrow"); }\n    void sing() { System.out.println("tweet"); }\n    public void fly() { System.out.println("flap"); }\n}')],
 ['Interface = capability; abstract class = shared base.', 'Use interfaces for flexibility.', 'You can combine both.'], ['Putting state in an abstract class that unrelated classes also need.']))

# final / sealed
T_.append(T('final-sealed', S, '🔒', 'final and sealed', 'Lock variables, methods and class hierarchies against change.',
 [('final variable', 'Can be assigned once. For references, the reference cannot change but the object may. Constants: static final.'),
  ('final method / class', 'A final method cannot be overridden; a final class cannot be extended (String). Helps security and immutability.'),
  ('sealed (Java 17)', 'sealed interface Shape permits Circle, Square limits which classes may extend. The compiler knows all cases, so switch can be exhaustive.', 'A guest list: only named classes may join.'),
  ('Other languages', 'C++: const, final (C++11), override. C#: sealed. Kotlin: sealed class. Python: Final from typing (hint only).')],
 [D('Sealed hierarchy', [('S', 320, 50, 'sealed Shape', ['permits Circle, Square'], 220), ('C', 160, 190, 'final Circle', None, 150), ('Q', 480, 190, 'final Square', None, 150), ('X', 320, 300, 'Triangle', ['not permitted'], 150)],
   [('C', 'S', 'extends', False), ('Q', 'S', 'extends', False), ('X', 'S', 'extends', True)],
   [('Shape is sealed: only listed subclasses allowed.', 'S:active'), ('Circle and Square are permitted.', 'C:found Q:found', 'C-S:active Q-S:active'), ('Triangle tries to extend Shape: compile error.', 'X:error', 'X-S:error'), ('A switch over Shape needs only Circle and Square cases.', 'S:done')], vb=(640, 340))],
 [E('final and sealed', java='final int MAX = 10;               // constant\nclass Base { final void core() {} } // cannot override\nsealed interface Shape permits Circle, Square {}\nrecord Circle(double r) implements Shape {}\nrecord Square(double s) implements Shape {}\ndouble area(Shape s) {\n    return switch (s) {\n        case Circle c -> Math.PI * c.r() * c.r();\n        case Square q -> q.s() * q.s();\n    };\n}')],
 ['final = no reassignment / override / extension.', 'sealed = closed list of subtypes.', 'final reference does not make the object immutable.'], ['Thinking final List means the list cannot change.']))

# nested classes
T_.append(T('nested-classes', S, '🪆', 'Inner, Nested & Anonymous Classes', 'Classes declared inside other classes or expressions.',
 [('Static nested class', 'Declared static inside another class. Does not need an outer instance. Used for helpers such as Builder or Map.Entry.'),
  ('Inner class', 'Non-static; each instance is tied to an outer object and can read its private fields.', 'A drawer built into a desk.'),
  ('Local and anonymous', 'A class defined inside a method; anonymous classes have no name and are created and defined in one expression: new Runnable() { ... }. Lambdas replace most anonymous classes for functional interfaces.'),
  ('Captured variables', 'Local/anonymous classes and lambdas can only capture effectively final locals.')],
 [D('Kinds of nested class', [('O', 320, 50, 'Outer', ['- secret'], 180), ('N', 120, 200, 'static Nested', ['no outer ref'], 160), ('I', 320, 200, 'Inner', ['has outer ref'], 160), ('A', 520, 200, 'new Runnable(){..}', ['anonymous'], 160)],
   [('N', 'O', 'inside', True), ('I', 'O', 'inside', True), ('A', 'O', 'inside', True)],
   [('Outer holds several kinds of nested classes.', 'O:active'), ('Static nested: independent of any Outer instance.', 'N:found', 'N-O:active'), ('Inner: bound to an Outer object, can read secret.', 'I:found', 'I-O:active'), ('Anonymous: one-off implementation, usually replaced by a lambda.', 'A:found', 'A-O:active')], vb=(680, 300))],
 [E('Nested examples', java='class Outer {\n    private int secret = 7;\n    static class Nested { }\n    class Inner { int peek() { return secret; } }\n}\nOuter o = new Outer();\nOuter.Inner in = o.new Inner();\nRunnable r = new Runnable() { public void run() { System.out.println("hi"); } };\nRunnable r2 = () -> System.out.println("hi");')],
 ['Static nested = no outer instance.', 'Inner = tied to outer instance.', 'Lambdas replace most anonymous classes.'], ['Inner classes leaking a reference to the outer object (memory leak).']))

# enums
T_.append(T('enums', S, '🎚️', 'Enums', 'A fixed set of named constants that can also hold fields and methods.',
 [('Basic', 'enum Day { MON, TUE } defines a type with exactly those instances. Safer than int or String constants.'),
  ('Rich enums', 'Java enums are classes: they can have fields, constructors (private), methods, and abstract methods per constant.', 'A menu with a fixed list of dishes.'),
  ('Useful APIs', 'values(), valueOf(), ordinal(), name(), switch support, EnumMap/EnumSet.'),
  ('Patterns', 'A single-constant enum is the simplest thread-safe Singleton; enums also model strategies and state.')],
 [C('Enum with fields', ['enum Size {', '    S(1), M(2), L(3);', '    private final int units;', '    Size(int u) { units = u; }', '    int units() { return units; }', '}', 'Size s = Size.M;', 'System.out.println(s + " " + s.units() + " " + s.ordinal());', 'System.out.println(Size.valueOf("L").units());'], [
   ('S(1), M(2), L(3);', {'S.units': 1, 'M.units': 2, 'L.units': 3}, None, 'Three instances are built once, when the enum loads.'),
   ('Size s = Size.M;', {'s': 'M'}, None, 'Pick one constant: no new, no copies.'),
   ('System.out.println(s + " "', {'s': 'M'}, 'M 2 1', 'name M, units 2, ordinal 1.'),
   ('Size.valueOf("L")', {}, '3', 'valueOf finds the constant by name.')])],
 [E('Enum with abstract method', java='enum Op {\n    ADD { int apply(int a, int b) { return a + b; } },\n    MUL { int apply(int a, int b) { return a * b; } };\n    abstract int apply(int a, int b);\n}\nSystem.out.println(Op.MUL.apply(3, 4)); // 12', cpp='enum class Color { Red, Green, Blue };', py='from enum import Enum\nclass Color(Enum):\n    RED = 1\n    GREEN = 2')],
 ['Enums are type-safe constants.', 'They can have state and behaviour.', 'Use EnumMap for enum keys.'], ['Using ordinal() for persistence: reordering breaks data.']))

save('30-relationships.json', T_)
