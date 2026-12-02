import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
T_ = []

def pat(id, emoji, title, sec, summ, intent, analogy, structure, when, watch, nodes, edges, steps, java, py=None, cpp=None, extra=None, vb=(680, 340), w=150):
    vis = [D(title + ' UML', nodes, edges, steps, vb=vb, w=w)] + (extra or [])
    return T(id, sec, emoji, title, summ,
      [('Intent', intent, analogy), ('Structure', structure), ('When to use', when), ('Watch out', watch)],
      vis, [E(title + ' code', java=java, py=py, cpp=cpp)],
      [summ, 'Use when: ' + when.split('.')[0] + '.'], [watch])

SC, SS, SB = 'Patterns: Creational', 'Patterns: Structural', 'Patterns: Behavioral'

T_.append(T('patterns-intro', 'Design Patterns', '🧰', 'Design Patterns Intro', 'Named, reusable solutions to recurring design problems (Gang of Four).',
 [('What they are', 'A pattern is a proven template for organising classes to solve a common problem. It is a vocabulary, not copy-paste code.', 'A recipe style: "braise" tells every cook what to do.'),
  ('Three families', 'Creational: how objects are made. Structural: how objects are composed into bigger structures. Behavioral: how objects communicate and share responsibility.'),
  ('How to use', 'Learn the problem first, then the pattern. Patterns apply SOLID: most rely on interfaces, composition and polymorphism.'),
  ('Risk', 'Forcing patterns where simple code works gives over-engineering. Apply when you feel the pain they remove.')],
 [TB('The 3 families', [('Pattern families and members.', [('GoF patterns', ['Family', 'Question it answers', 'Patterns in this course'], [['Creational', 'How do I create objects flexibly?', 'Singleton, Factory Method, Abstract Factory, Builder, Prototype'], ['Structural', 'How do I assemble objects?', 'Adapter, Decorator, Facade, Proxy, Composite'], ['Behavioral', 'How do objects collaborate?', 'Observer, Strategy, Command, State, Template Method, Iterator']], {})]),
   ('Creational: object creation.', [('GoF patterns', ['Family', 'Question it answers', 'Patterns in this course'], [['Creational', 'How do I create objects flexibly?', 'Singleton, Factory Method, Abstract Factory, Builder, Prototype'], ['Structural', 'How do I assemble objects?', 'Adapter, Decorator, Facade, Proxy, Composite'], ['Behavioral', 'How do objects collaborate?', 'Observer, Strategy, Command, State, Template Method, Iterator']], {0: 'found'})]),
   ('Structural: composition of classes and objects.', [('GoF patterns', ['Family', 'Question it answers', 'Patterns in this course'], [['Creational', 'How do I create objects flexibly?', 'Singleton, Factory Method, Abstract Factory, Builder, Prototype'], ['Structural', 'How do I assemble objects?', 'Adapter, Decorator, Facade, Proxy, Composite'], ['Behavioral', 'How do objects collaborate?', 'Observer, Strategy, Command, State, Template Method, Iterator']], {1: 'found'})]),
   ('Behavioral: algorithms and responsibilities.', [('GoF patterns', ['Family', 'Question it answers', 'Patterns in this course'], [['Creational', 'How do I create objects flexibly?', 'Singleton, Factory Method, Abstract Factory, Builder, Prototype'], ['Structural', 'How do I assemble objects?', 'Adapter, Decorator, Facade, Proxy, Composite'], ['Behavioral', 'How do objects collaborate?', 'Observer, Strategy, Command, State, Template Method, Iterator']], {2: 'found'})])])],
 [E('Pattern template', explain='Every pattern card in this course answers: Intent, Structure (UML), When to use, Watch out. Learn to recognise the problem first.', java='// Example of recognising a pattern by its shape\ninterface Payment { void pay(int amt); }   // Strategy shape\nclass Cart { Payment p; void checkout(int a) { p.pay(a); } }')],
 ['Patterns are vocabulary for design.', 'Three families: creational, structural, behavioral.', 'Do not force them.']))

# Singleton
sing = ['class Singleton {', '    private static volatile Singleton inst;', '    private Singleton() { }', '    static Singleton get() {', '        if (inst == null) {', '            synchronized (Singleton.class) {', '                if (inst == null) inst = new Singleton();', '            }', '        }', '        return inst;', '    }', '}']
T_.append(T('singleton', SC, '1️⃣', 'Singleton', 'Exactly one instance, with a global access point.',
 [('Intent', 'Guarantee one instance of a class and provide one place to get it. Use a private constructor and a static accessor.', 'The president of a country: one at a time.'),
  ('Thread-safe variants', 'Eager: static final instance created at class load (simple, safe). Synchronized getInstance (safe, slow). Double-checked locking with volatile (fast). Holder idiom: static inner class loaded lazily and safely. Enum singleton: simplest, also safe against reflection and serialization.'),
  ('When to use', 'Truly single shared resource: configuration, logger, connection pool. Often a DI-managed single instance is better.'),
  ('Watch out', 'It is global state: hard to test, hides dependencies, can violate SRP. Without volatile, double-checked locking is broken.')],
 [C('Double-checked locking trace', sing, [
   ('static Singleton get()', {'inst': 'null', 'thread': 'T1'}, None, 'T1 calls get().'),
   ('if (inst == null) {', {'inst': 'null'}, None, 'First check (no lock): null, so go on.'),
   ('synchronized', {'lock': 'T1'}, None, 'T1 takes the lock. T2 arriving now must wait.'),
   ('if (inst == null) inst', {'inst': '->S#1'}, None, 'Second check inside the lock, then create the instance.'),
   ('return inst;', {'inst': '->S#1'}, None, 'T1 returns; lock released.'),
   ('static Singleton get()', {'thread': 'T2'}, None, 'T2 calls get() later.'),
   ('if (inst == null) {', {'inst': '->S#1'}, None, 'First check is false: skip the lock entirely (fast path).'),
   ('return inst;', {'inst': '->S#1'}, None, 'T2 gets the same instance.')]),
  D('Singleton UML', [('S', 320, 100, 'Singleton', ['- static inst', '- Singleton()', '+ static get()'], 240), ('C', 120, 280, 'Client A', None, 120), ('C2', 520, 280, 'Client B', None, 120)],
   [('C', 'S', 'get()', True), ('C2', 'S', 'get()', True)],
   [('Constructor is private: nobody else can call new.', 'S:active'), ('Client A asks for the instance.', 'C:current S:found', 'C-S:active'), ('Client B gets the very same object.', 'C2:current S:found', 'C2-S:active')], vb=(640, 340))],
 [E('Singleton variants', java='// Enum (best)\nenum Config { INSTANCE; int port = 8080; }\n\n// Holder idiom (lazy + thread-safe)\nclass Logger {\n    private Logger() {}\n    private static class Holder { static final Logger I = new Logger(); }\n    static Logger get() { return Holder.I; }\n}', py='class Singleton:\n    _inst = None\n    def __new__(cls):\n        if cls._inst is None:\n            cls._inst = super().__new__(cls)\n        return cls._inst', cpp='class Logger {\n    Logger() {}\npublic:\n    static Logger& get() { static Logger inst; return inst; }  // thread-safe in C++11\n    Logger(const Logger&) = delete;\n};')],
 ['One instance, private constructor, static accessor.', 'Prefer enum or holder idiom in Java.', 'Beware global state.'], ['Double-checked locking without volatile.']))

T_.append(pat('factory-method', '🏭', 'Factory Method', SC, 'Let subclasses decide which concrete product to create.',
 'Define a method for creating an object but let subclasses choose the class to instantiate. Callers use the product interface only.', 'A pizza shop franchise: each shop makes the local style from the same menu.',
 'Creator declares factoryMethod() returning Product; ConcreteCreators override it to return ConcreteProducts.', 'You do not know exact types beforehand, or want subclasses/plugins to decide. Replaces scattered new + if/else.', 'More classes. A simple static factory may be enough.',
 [('Cr', 160, 50, 'Creator', ['+ create(): Product', '+ operate()'], 190), ('CC', 160, 250, 'DogCreator', ['+ create()'], 170), ('P', 480, 50, '<<interface>> Animal', ['+ speak()'], 190), ('CP', 480, 250, 'Dog', ['+ speak()'], 130)],
 [('CC', 'Cr', 'extends', False), ('CP', 'P', 'implements', True), ('Cr', 'P', 'creates', True), ('CC', 'CP', 'new', True)],
 [('Creator works with the Animal interface only.', 'Cr:active P:active', 'Cr-P:active'), ('Dog implements Animal.', 'CP:new', 'CP-P:active'), ('DogCreator overrides create() to return a Dog.', 'CC:new', 'CC-Cr:active'), ('operate() calls create() and uses the Animal without knowing it is a Dog.', 'Cr:found CC:found CP:found', 'CC-CP:active')],
 'interface Animal { String speak(); }\nclass Dog implements Animal { public String speak() { return "Woof"; } }\nclass Cat implements Animal { public String speak() { return "Meow"; } }\nabstract class Creator {\n    abstract Animal create();            // factory method\n    void operate() { System.out.println(create().speak()); }\n}\nclass DogCreator extends Creator { Animal create() { return new Dog(); } }\nnew DogCreator().operate();   // Woof',
 py='class Creator:\n    def create(self): raise NotImplementedError\n    def operate(self): print(self.create().speak())\nclass DogCreator(Creator):\n    def create(self): return Dog()'))

T_.append(pat('abstract-factory', '🏗️', 'Abstract Factory', SC, 'Create families of related objects without naming their concrete classes.',
 'An interface with several creation methods (createButton, createCheckbox). Each concrete factory builds a consistent family (Dark, Light).', 'Furniture shop collections: Modern set or Victorian set, never mixed.',
 'AbstractFactory declares create methods; ConcreteFactories implement them; clients receive a factory and use only abstract products.', 'Products must be used together, and you want to swap the whole family (themes, OS widgets, DB drivers).', 'Adding a new product type changes every factory.',
 [('AF', 320, 40, '<<interface>> GuiFactory', ['+ button()', '+ checkbox()'], 230), ('DF', 130, 180, 'DarkFactory', None, 150), ('LF', 510, 180, 'LightFactory', None, 150), ('DB', 130, 300, 'DarkButton', None, 140), ('LB', 510, 300, 'LightButton', None, 140), ('B', 320, 300, '<<interface>> Button', None, 150)],
 [('DF', 'AF', '', True), ('LF', 'AF', '', True), ('DF', 'DB', 'creates', True), ('LF', 'LB', 'creates', True), ('DB', 'B', '', True), ('LB', 'B', '', True)],
 [('GuiFactory defines a family of creators.', 'AF:active'), ('DarkFactory builds only Dark products.', 'DF:found DB:new', 'DF-AF:active DF-DB:active'), ('LightFactory builds only Light products.', 'LF:found LB:new', 'LF-AF:active LF-LB:active'), ('Both products satisfy the Button interface: client code is theme-agnostic.', 'B:done DB:done LB:done', 'DB-B:active LB-B:active')],
 'interface GuiFactory { Button button(); Checkbox checkbox(); }\nclass DarkFactory implements GuiFactory {\n    public Button button() { return new DarkButton(); }\n    public Checkbox checkbox() { return new DarkCheckbox(); }\n}\nclass App {\n    App(GuiFactory f) { Button b = f.button(); b.render(); }\n}\nnew App(new DarkFactory());', vb=(660, 360)))

T_.append(pat('builder', '🧱', 'Builder', SC, 'Build a complex object step by step with readable code.',
 'Separate construction from representation. Chain setter-like calls, then build(). Avoids telescoping constructors with many parameters.', 'Ordering a custom burger: add each ingredient, then get it.',
 'Builder holds temporary fields and fluent methods returning this; build() validates and returns the immutable product.', 'Many optional parameters, immutable objects, or construction in steps (HTTP requests, SQL queries, configs).', 'Extra code. Lombok or records may help. Validate in build().',
 [('Cl', 100, 60, 'Client', None, 110), ('B', 330, 60, 'Pizza.Builder', ['+ size(s)', '+ cheese()', '+ build()'], 200), ('P', 330, 250, 'Pizza', ['- size', '- cheese', '- pepperoni'], 200)],
 [('Cl', 'B', 'chains', False), ('B', 'P', 'creates', True)],
 [('Client wants a Pizza with several options.', 'Cl:active'), ('builder.size(12) stores one option and returns the builder.', 'B:active', 'Cl-B:active'), ('.cheese().pepperoni() add more options.', 'B:current', 'Cl-B:active'), ('.build() validates and constructs the finished, immutable Pizza.', 'P:new B:found', 'B-P:active')],
 'class Pizza {\n    private final int size; private final boolean cheese, pepperoni;\n    private Pizza(Builder b) { size = b.size; cheese = b.cheese; pepperoni = b.pepperoni; }\n    static class Builder {\n        private int size = 10; private boolean cheese, pepperoni;\n        Builder size(int s) { size = s; return this; }\n        Builder cheese() { cheese = true; return this; }\n        Builder pepperoni() { pepperoni = true; return this; }\n        Pizza build() { return new Pizza(this); }\n    }\n}\nPizza p = new Pizza.Builder().size(12).cheese().pepperoni().build();',
 py='class Pizza:\n    def __init__(self, size=10, cheese=False): ...\np = Pizza(size=12, cheese=True)   # keyword args often replace Builder'))

T_.append(pat('prototype', '🐑', 'Prototype', SC, 'Create new objects by cloning an existing one.',
 'Clone a pre-configured prototype instead of building from scratch. The object knows how to copy itself.', 'Photocopying a filled form and changing one field.',
 'Prototype interface declares clone(); concrete classes implement it (usually a deep copy). A registry may store ready prototypes.', 'Creation is expensive, or you need many near-identical objects, or you do not know the concrete class (only a reference).', 'Deep vs shallow copy bugs, cyclic references.',
 [('P', 320, 50, '<<interface>> Shape', ['+ copy(): Shape'], 220), ('C', 160, 220, 'Circle', ['- r', '+ copy()'], 170), ('Q', 480, 220, 'Square', ['- s', '+ copy()'], 170), ('Cl', 320, 320, 'Client', None, 120)],
 [('C', 'P', '', True), ('Q', 'P', '', True), ('Cl', 'P', 'copy()', False)],
 [('Shape declares copy().', 'P:active'), ('Circle and Square implement copy() returning a clone of themselves.', 'C:found Q:found', 'C-P:active Q-P:active'), ('Client copies through the interface, not knowing the class.', 'Cl:current P:found', 'Cl-P:active'), ('The clone can be tweaked without re-running costly setup.', 'C:new')],
 'interface Shape { Shape copy(); }\nclass Circle implements Shape {\n    int r;\n    Circle(int r) { this.r = r; }\n    Circle(Circle o) { this.r = o.r; }\n    public Shape copy() { return new Circle(this); }\n}\nShape a = new Circle(5);\nShape b = a.copy();',
 py='import copy\nb = copy.deepcopy(a)'))

# Structural
T_.append(pat('adapter', '🔌', 'Adapter', SS, 'Make an incompatible interface work with the one the client expects.',
 'Wrap an existing class and translate calls from the target interface to the wrapped one.', 'A travel plug adapter.',
 'Client uses Target. Adapter implements Target and holds an Adaptee, delegating with conversion.', 'Integrating legacy or third-party code you cannot change.', 'Too many adapters hint at poor interface design.',
 [('Cl', 100, 150, 'Client', None, 110), ('T', 320, 60, '<<interface>> Charger', ['+ chargeUSB()'], 200), ('A', 320, 250, 'EuAdapter', ['- plug: EuPlug', '+ chargeUSB()'], 200), ('Ad', 560, 250, 'EuPlug', ['+ send230V()'], 150)],
 [('Cl', 'T', 'uses', False), ('A', 'T', '', True), ('A', 'Ad', 'wraps', False)],
 [('Client expects Charger.chargeUSB().', 'Cl:active T:active', 'Cl-T:active'), ('EuPlug has a different method: send230V().', 'Ad:error'), ('EuAdapter implements Charger and holds an EuPlug.', 'A:new', 'A-T:active A-Ad:active'), ('chargeUSB() converts and delegates to send230V().', 'A:found Ad:found', 'A-Ad:active')], 
 'interface Charger { void chargeUSB(); }\nclass EuPlug { void send230V() { System.out.println("230V"); } }\nclass EuAdapter implements Charger {\n    private final EuPlug plug;\n    EuAdapter(EuPlug p) { plug = p; }\n    public void chargeUSB() { plug.send230V(); }\n}\nCharger c = new EuAdapter(new EuPlug());\nc.chargeUSB();', vb=(700, 340)))

dec = ['interface Coffee { double cost(); String desc(); }', 'class Plain implements Coffee {', '    public double cost() { return 2; }', '    public String desc() { return "coffee"; }', '}', 'class Milk implements Coffee {', '    private Coffee c; Milk(Coffee c) { this.c = c; }', '    public double cost() { return c.cost() + 0.5; }', '    public String desc() { return c.desc() + "+milk"; }', '}', 'Coffee c = new Milk(new Milk(new Plain()));', 'System.out.println(c.desc() + " " + c.cost());']
T_.append(T('decorator', SS, '🎁', 'Decorator', 'Add behaviour to an object dynamically by wrapping it.',
 [('Intent', 'Wrap an object in another with the same interface that adds behaviour before/after delegating. Stack as many wrappers as you like.', 'Gift wrapping: layer paper, ribbon, bow.'),
  ('Structure', 'Component interface; ConcreteComponent; Decorator holds a Component and implements the interface; ConcreteDecorators add features. Java I/O (BufferedReader(new FileReader())) uses it.'),
  ('When to use', 'Optional features in many combinations, where subclassing would explode. Follows OCP.'),
  ('Watch out', 'Many small objects; order of wrapping matters; identity checks (==) see the wrapper.')],
 [C('Wrapping coffee', dec, [
   ('new Milk(new Milk(new Plain()))', {}, None, 'Build from inside out: Plain, wrapped by Milk, wrapped again by Milk.'),
   ('c.desc()', {'outer': 'Milk2'}, None, 'Call outer decorator.'),
   ('c.desc() + "+milk"', {'outer': 'Milk2 -> Milk1'}, None, 'Outer delegates to inner Milk, which delegates to Plain.'),
   ('return "coffee"', {}, None, 'Plain answers "coffee".'),
   ('c.cost() + 0.5', {'plain': 2, 'milk1': 2.5, 'milk2': 3.0}, None, 'Each layer adds 0.5 on the way back.'),
   ('System.out.println(c.desc()', {}, 'coffee+milk+milk 3.0', 'Result shows both wrappers applied.')]),
  D('Decorator UML', [('I', 320, 40, '<<interface>> Coffee', ['+ cost()'], 200), ('P', 130, 190, 'Plain', None, 120), ('D', 510, 190, 'Milk', ['- c: Coffee'], 140)],
   [('P', 'I', '', True), ('D', 'I', '', True), ('D', 'I', 'wraps', False)],
   [('All share the Coffee interface.', 'I:active'), ('Plain is the base object.', 'P:found', 'P-I:active'), ('Milk implements Coffee and also holds a Coffee.', 'D:found', 'D-I:active')], vb=(640, 300))],
 [E('Decorator', java='// see trace\nCoffee c = new Milk(new Milk(new Plain()));', py='class Milk:\n    def __init__(self, c): self.c = c\n    def cost(self): return self.c.cost() + 0.5')],
 ['Same interface, wraps another.', 'Stackable behaviour.', 'Alternative to subclass explosion.'], ['Depending on wrapper order.']))

T_.append(pat('facade', '🏢', 'Facade', SS, 'Offer one simple entry point to a complex subsystem.',
 'A facade class hides many classes behind a few easy methods.', 'A hotel concierge arranges taxi, table and tickets for you.',
 'Facade holds subsystem objects and offers high-level methods. Clients may still use subsystems directly if needed.', 'Complex library or legacy subsystem; you want layers and less coupling.', 'Facade must not become a god object.',
 [('Cl', 100, 150, 'Client', None, 110), ('F', 320, 150, 'HomeTheater', ['+ watchMovie()'], 190), ('A', 560, 50, 'Amplifier', None, 120), ('P', 560, 150, 'Projector', None, 120), ('L', 560, 250, 'Lights', None, 120)],
 [('Cl', 'F', 'one call', False), ('F', 'A', '', False), ('F', 'P', '', False), ('F', 'L', '', False)],
 [('Without a facade the client juggles three subsystems.', 'A:active P:active L:active'), ('Client calls watchMovie() only.', 'Cl:current F:active', 'Cl-F:active'), ('Facade dims lights, turns on projector, sets amp volume.', 'F:found L:found P:found A:found', 'F-A:active F-P:active F-L:active')],
 'class HomeTheater {\n    private Amplifier amp; private Projector proj; private Lights lights;\n    void watchMovie() {\n        lights.dim(10);\n        proj.on();\n        amp.setVolume(5);\n    }\n}\nnew HomeTheater(...).watchMovie();', vb=(700, 320)))

T_.append(pat('proxy', '🛡️', 'Proxy', SS, 'A stand-in object that controls access to another.',
 'Proxy has the same interface as the real subject and decides when and how to forward: lazy loading (virtual), access control (protection), remote calls, caching, logging.', 'A bank cheque stands in for cash and controls access to it.',
 'Subject interface; RealSubject; Proxy holds RealSubject (or creates it lazily) and implements Subject.', 'Expensive creation, permission checks, remote objects, caching. Spring AOP and Hibernate lazy loading use proxies.', 'Adds indirection and latency. Differs from Decorator: proxy controls access; decorator adds behaviour.',
 [('Cl', 100, 150, 'Client', None, 110), ('S', 340, 50, '<<interface>> Image', ['+ show()'], 190), ('P', 340, 250, 'ImageProxy', ['- real', '+ show()'], 190), ('R', 580, 250, 'RealImage', ['+ show()'], 140)],
 [('Cl', 'S', 'uses', False), ('P', 'S', '', True), ('R', 'S', '', True), ('P', 'R', 'lazy new', False)],
 [('Client uses Image.', 'Cl:active S:active', 'Cl-S:active'), ('Client actually holds an ImageProxy.', 'P:found', 'P-S:active'), ('First show(): proxy loads RealImage from disk (expensive).', 'R:new', 'P-R:active'), ('Later calls reuse the loaded RealImage.', 'R:done P:done')],
 'interface Image { void show(); }\nclass RealImage implements Image {\n    RealImage(String f) { System.out.println("loading " + f); }\n    public void show() { System.out.println("showing"); }\n}\nclass ImageProxy implements Image {\n    private RealImage real; private final String file;\n    ImageProxy(String f) { file = f; }\n    public void show() {\n        if (real == null) real = new RealImage(file);  // lazy\n        real.show();\n    }\n}', vb=(700, 340)))

T_.append(pat('composite', '🌳', 'Composite', SS, 'Treat single objects and groups of objects uniformly in a tree.',
 'Leaf and Composite share one interface; a Composite holds children (leaves or other composites) and forwards operations recursively.', 'Files and folders: both have a size; a folder\'s size is the sum of its content.',
 'Component interface; Leaf; Composite with a children list and add/remove.', 'Part-whole hierarchies: file systems, UI widgets, org charts, expression trees.', 'Interface may become too general; leaves get meaningless add().',
 [('C', 320, 40, '<<interface>> Node', ['+ size()'], 190), ('F', 160, 190, 'File', ['- bytes', '+ size()'], 150), ('D', 480, 190, 'Folder', ['- children', '+ size()'], 160), ('N', 480, 300, 'Node...', None, 120)],
 [('F', 'C', '', True), ('D', 'C', '', True), ('D', 'N', 'has 0..*', False)],
 [('Node is the common interface.', 'C:active'), ('File is a leaf: size() returns its bytes.', 'F:found', 'F-C:active'), ('Folder is a composite: size() sums its children.', 'D:found', 'D-C:active'), ('Children are Nodes too, so folders nest to any depth.', 'N:new', 'D-N:active')],
 'interface Node { int size(); }\nclass File implements Node {\n    int bytes; File(int b) { bytes = b; }\n    public int size() { return bytes; }\n}\nclass Folder implements Node {\n    List<Node> kids = new ArrayList<>();\n    void add(Node n) { kids.add(n); }\n    public int size() { return kids.stream().mapToInt(Node::size).sum(); }\n}', vb=(640, 350)))

# Behavioral
obs = ['interface Observer { void update(int temp); }', 'class Display implements Observer {', '    String n; Display(String n) { this.n = n; }', '    public void update(int t) { System.out.println(n + " sees " + t); }', '}', 'class Station {', '    List<Observer> obs = new ArrayList<>();', '    void add(Observer o) { obs.add(o); }', '    void set(int t) { for (Observer o : obs) o.update(t); }', '}', 'Station s = new Station();', 's.add(new Display("A")); s.add(new Display("B"));', 's.set(25);']
T_.append(T('observer', SB, '📣', 'Observer', 'When one object changes, all subscribers are notified automatically.',
 [('Intent', 'Define a one-to-many dependency: a Subject keeps a list of Observers and calls update() on each when its state changes.', 'YouTube: subscribers get notified of every new video.'),
  ('Structure', 'Subject (attach, detach, notify), Observer interface, ConcreteObservers. Push (send data) or pull (observer asks subject).'),
  ('When to use', 'Event systems, GUI listeners, model-view updates, pub/sub. Loose coupling between source and listeners.'),
  ('Watch out', 'Memory leaks if observers are never removed, unexpected update order, cascading updates.')],
 [C('Notify subscribers', obs, [
   ('Station s = new Station();', {'obs': '[]'}, None, 'Subject with no observers.'),
   ('s.add(new Display("A"))', {'obs': '[A, B]'}, None, 'Two observers registered.'),
   ('s.set(25);', {'t': 25}, None, 'State changes: notify all.'),
   ('for (Observer o : obs)', {'o': 'A', 't': 25}, None, 'First observer.'),
   ('System.out.println(n + " sees "', {'o': 'A'}, 'A sees 25', 'A prints.'),
   ('for (Observer o : obs)', {'o': 'B', 't': 25}, None, 'Second observer.'),
   ('System.out.println(n + " sees "', {'o': 'B'}, 'B sees 25', 'B prints. Subject never knew their concrete types.')]),
  D('Observer UML', [('S', 160, 60, 'Station (Subject)', ['- observers', '+ add()', '+ set(t)'], 220), ('O', 480, 60, '<<interface>> Observer', ['+ update(t)'], 220), ('A', 360, 250, 'DisplayA', None, 130), ('B', 560, 250, 'DisplayB', None, 130)],
   [('S', 'O', 'notifies *', False), ('A', 'O', '', True), ('B', 'O', '', True)],
   [('Subject only knows the Observer interface.', 'S:active O:active', 'S-O:active'), ('Displays implement Observer and subscribe.', 'A:found B:found', 'A-O:active B-O:active'), ('set(t) triggers update(t) on every subscriber.', 'S:swap A:current B:current')], vb=(700, 330))],
 [E('Observer', java='// see trace', py='class Subject:\n    def __init__(self): self.obs = []\n    def set(self, t):\n        for o in self.obs: o(t)\ns = Subject()\ns.obs.append(lambda t: print("A sees", t))\ns.set(25)', cpp='vector<function<void(int)>> obs;\nfor (auto& f : obs) f(25);')],
 ['One-to-many change notification.', 'Subject knows only the interface.', 'Always allow unsubscribe.'], ['Forgetting to detach observers.']))

strat = ['interface Pay { void pay(int a); }', 'class Card implements Pay { public void pay(int a) { System.out.println("card " + a); } }', 'class Cash implements Pay { public void pay(int a) { System.out.println("cash " + a); } }', 'class Cart {', '    Pay p;', '    void setPay(Pay p) { this.p = p; }', '    void checkout(int a) { p.pay(a); }', '}', 'Cart c = new Cart();', 'c.setPay(new Card()); c.checkout(10);', 'c.setPay(new Cash()); c.checkout(20);']
T_.append(T('strategy', SB, '♟️', 'Strategy', 'Swap algorithms at run time behind a common interface.',
 [('Intent', 'Encapsulate each algorithm in its own class with a shared interface; the context holds one and delegates.', 'Choosing a route in a map app: walk, car, bike.'),
  ('Structure', 'Strategy interface; ConcreteStrategies; Context with a strategy field and a setter. In modern Java a lambda can be the strategy.'),
  ('When to use', 'Several ways to do one thing (sorting, pricing, validation, payment). Removes if/else chains; applies OCP.'),
  ('Watch out', 'Clients must know which strategy to choose. Overkill for two stable branches.')],
 [C('Switching strategy', strat, [
   ('Cart c = new Cart();', {'p': 'null'}, None, 'Context created.'),
   ('c.setPay(new Card());', {'p': 'Card'}, None, 'Inject Card strategy.'),
   ('void checkout(int a)', {'a': 10, 'p': 'Card'}, None, 'checkout delegates.'),
   ('class Card', {}, 'card 10', 'Card.pay runs.'),
   ('c.setPay(new Cash());', {'p': 'Cash'}, None, 'Strategy swapped at run time.'),
   ('class Cash', {'a': 20}, 'cash 20', 'Cash.pay runs. Cart code never changed.')]),
  D('Strategy UML', [('C', 150, 100, 'Cart (Context)', ['- p: Pay', '+ checkout()'], 200), ('I', 450, 100, '<<interface>> Pay', ['+ pay(a)'], 190), ('A', 340, 270, 'Card', None, 110), ('B', 560, 270, 'Cash', None, 110)],
   [('C', 'I', 'has-a', False), ('A', 'I', '', True), ('B', 'I', '', True)],
   [('Context depends on the Pay interface.', 'C:active I:active', 'C-I:active'), ('Concrete strategies implement it.', 'A:found B:found', 'A-I:active B-I:active'), ('Swap one for the other at run time.', 'A:swap B:swap')], vb=(680, 330))],
 [E('Strategy with lambda', java='Cart c = new Cart();\nc.setPay(a -> System.out.println("card " + a));\nc.checkout(10);', py='def card(a): print("card", a)\nclass Cart:\n    def __init__(self, p): self.p = p\n    def checkout(self, a): self.p(a)', cpp='function<void(int)> pay = [](int a){ cout << "card " << a; };')],
 ['Interchangeable algorithms.', 'Context delegates.', 'Replaces if/else chains.'], ['Using it for two trivial branches.']))

T_.append(pat('command', '🧾', 'Command', SB, 'Wrap a request as an object so it can be queued, logged or undone.',
 'Turn an action into an object with execute() (and undo()). The invoker triggers commands without knowing the receiver.', 'A restaurant order slip passed from waiter to chef.',
 'Command interface; ConcreteCommand holds a Receiver; Invoker keeps command(s); Client wires them.', 'Undo/redo, macros, job queues, menu buttons, transactions.', 'Many small classes.',
 [('I', 110, 150, 'Remote (Invoker)', ['- cmd', '+ press()'], 190), ('C', 340, 50, '<<interface>> Command', ['+ execute()', '+ undo()'], 220), ('L', 340, 250, 'LightOnCmd', ['- light'], 180), ('R', 580, 250, 'Light (Receiver)', ['+ on()', '+ off()'], 150)],
 [('I', 'C', 'holds', False), ('L', 'C', '', True), ('L', 'R', 'calls', False)],
 [('Invoker knows only Command.', 'I:active C:active', 'I-C:active'), ('LightOnCmd implements Command.', 'L:found', 'L-C:active'), ('press() -> execute() -> light.on().', 'I:current L:current R:swap', 'L-R:active'), ('undo() calls light.off(): history stack enables undo.', 'R:done')],
 'interface Command { void execute(); void undo(); }\nclass LightOn implements Command {\n    Light l; LightOn(Light l) { this.l = l; }\n    public void execute() { l.on(); }\n    public void undo() { l.off(); }\n}\nclass Remote {\n    Deque<Command> hist = new ArrayDeque<>();\n    void press(Command c) { c.execute(); hist.push(c); }\n    void undo() { hist.pop().undo(); }\n}', vb=(700, 340)))

T_.append(pat('state', '🚦', 'State', SB, 'An object changes behaviour when its internal state changes.',
 'Move state-specific behaviour into separate State classes; the context delegates to the current state, which can switch the context to another state.', 'A traffic light: same signal, different behaviour per colour.',
 'State interface; ConcreteStates; Context holds the current State and a setState().', 'Large switch on a status field (order: NEW, PAID, SHIPPED), vending machines, workflows, game characters.', 'Many classes; transitions spread across states.',
 [('C', 100, 150, 'Context (Door)', ['- state', '+ push()'], 170), ('S', 340, 50, '<<interface>> State', ['+ push(ctx)'], 190), ('A', 260, 270, 'Closed', None, 120), ('B', 440, 270, 'Open', None, 120)],
 [('C', 'S', 'delegates', False), ('A', 'S', '', True), ('B', 'S', '', True), ('A', 'B', 'push', False), ('B', 'A', 'push', False)],
 [('Context delegates push() to its current state.', 'C:active S:active', 'C-S:active'), ('State = Closed: push() opens the door.', 'A:current C:current', 'A-B:active'), ('State switches to Open.', 'B:current', 'A-B:active'), ('Now push() closes it: same call, different behaviour.', 'B:current C:current', 'B-A:active')],
 'interface State { void push(Door d); }\nclass Closed implements State {\n    public void push(Door d) { System.out.println("opening"); d.set(new Open()); }\n}\nclass Open implements State {\n    public void push(Door d) { System.out.println("closing"); d.set(new Closed()); }\n}\nclass Door {\n    private State s = new Closed();\n    void set(State n) { s = n; }\n    void push() { s.push(this); }\n}', vb=(640, 340)))

tm = ['abstract class Drink {', '    final void make() { boil(); brew(); pour(); }', '    void boil() { System.out.println("boil"); }', '    abstract void brew();', '    void pour() { System.out.println("pour"); }', '}', 'class Tea extends Drink {', '    void brew() { System.out.println("steep tea"); }', '}', 'new Tea().make();']
T_.append(T('template-method', SB, '📋', 'Template Method', 'A base class fixes the algorithm skeleton; subclasses fill in steps.',
 [('Intent', 'Define the steps of an algorithm in a final method of the base class; some steps are abstract or overridable hooks.', 'A recipe outline: every drink boils, brews, pours; only brewing differs.'),
  ('Structure', 'Abstract class with template method (final) + primitive operations (abstract) + hooks (optional) ; ConcreteClasses override the steps.'),
  ('When to use', 'Several classes share the same workflow but differ in details. Frameworks use it ("Hollywood principle: don\'t call us, we\'ll call you").'),
  ('Watch out', 'Uses inheritance, so it is rigid. Strategy is the composition-based alternative.')],
 [C('Template running', tm, [
   ('new Tea().make();', {}, None, 'make() is inherited from Drink and is final.'),
   ('final void make()', {}, None, 'It runs the fixed order: boil, brew, pour.'),
   ('void boil()', {}, 'boil', 'Shared step from the base class.'),
   ('abstract void brew();', {}, None, 'brew() is abstract: dispatch goes to Tea.'),
   ('void brew() { System.out.println("steep', {}, 'steep tea', 'Tea supplies the variable step.'),
   ('void pour()', {}, 'pour', 'Shared step again.')]),
  D('Template Method UML', [('A', 320, 70, 'Drink (abstract)', ['+ final make()', '# brew() abstract'], 230), ('T', 160, 250, 'Tea', ['# brew()'], 150), ('C', 480, 250, 'Coffee', ['# brew()'], 150)],
   [('T', 'A', 'extends', False), ('C', 'A', 'extends', False)],
   [('make() fixes the algorithm order.', 'A:active'), ('Tea fills in brew().', 'T:found', 'T-A:active'), ('Coffee fills in brew() differently.', 'C:found', 'C-A:active')], vb=(640, 330))],
 [E('Template Method', java='// see trace', py='class Drink:\n    def make(self): self.boil(); self.brew(); self.pour()\n    def brew(self): raise NotImplementedError')],
 ['Skeleton in base, steps in subclasses.', 'Make the template method final.', 'Strategy is the composition alternative.'], ['Too many hooks make the flow hard to follow.']))

T_.append(pat('iterator', '🔁', 'Iterator', SB, 'Traverse a collection without exposing its internal structure.',
 'An iterator object provides hasNext() and next(). Different collections give iterators that hide arrays, lists or trees.', 'A TV remote\'s "next channel" button.',
 'Iterable returns Iterator; ConcreteIterator tracks position. Java for-each uses Iterable/Iterator.', 'Uniform traversal, multiple simultaneous traversals, custom collections (trees, graphs).', 'ConcurrentModificationException if the list changes while iterating; use iterator.remove().',
 [('I', 150, 60, '<<interface>> Iterable', ['+ iterator()'], 200), ('It', 480, 60, '<<interface>> Iterator', ['+ hasNext()', '+ next()'], 200), ('L', 150, 250, 'NameList', ['- names[]'], 160), ('LI', 480, 250, 'NameIterator', ['- index'], 170)],
 [('I', 'It', 'creates', False), ('L', 'I', '', True), ('LI', 'It', '', True), ('L', 'LI', 'creates', False)],
 [('Iterable promises an iterator.', 'I:active It:active', 'I-It:active'), ('NameList implements Iterable.', 'L:found', 'L-I:active'), ('It returns a NameIterator that remembers the position.', 'LI:new', 'L-LI:active LI-It:active'), ('Client loops with hasNext()/next() and never sees the array.', 'LI:done')],
 'class NameList implements Iterable<String> {\n    private String[] names = {"A", "B", "C"};\n    public Iterator<String> iterator() {\n        return new Iterator<>() {\n            int i = 0;\n            public boolean hasNext() { return i < names.length; }\n            public String next() { return names[i++]; }\n        };\n    }\n}\nfor (String n : new NameList()) System.out.println(n);',
 py='class NameList:\n    def __iter__(self):\n        yield from ["A", "B", "C"]\nfor n in NameList(): print(n)'))

save('50-patterns.json', T_)
