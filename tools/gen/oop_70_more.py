import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
import math
from collections import OrderedDict

SM = 'Patterns: More'
SU = 'UML & Concurrency'
SP = 'More Practice Designs'
P70, P80 = [], []

def TR(title, code, steps):
    return C(title, code.split('\n'), steps)

def MT(lst, sec, id, emoji, title, summ, intent, analogy, structure, when, watch, nodes, edges, dsteps, trace, java, py=None, take=None, vb=(680, 340), w=150, extra=None):
    vis = [D(title + ' UML' if sec == SM else title + ' class diagram', nodes, edges, dsteps, vb=vb, w=w)]
    if trace: vis.append(trace)
    ex = [E(title + ' code', java=java, py=py)] + (extra or [])
    lst.append(T(id, sec, emoji, title, summ,
        [('Intent', intent, analogy), ('Structure', structure), ('When to use', when), ('Watch out', watch)],
        vis, ex, take or [summ, 'Use when: ' + when.split('.')[0] + '.'], [watch]))

# ---------------- 1. Chain of Responsibility (real simulation)
class H:
    def __init__(s, name, limit): s.name, s.limit, s.next, s.log = name, limit, None, None
    def handle(s, amt, log):
        log.append(('enter', s.name, amt))
        if amt <= s.limit: log.append(('done', s.name, amt)); return s.name
        if s.next: log.append(('pass', s.name, amt)); return s.next.handle(amt, log)
        log.append(('fail', s.name, amt)); return None
l1, l2, l3 = H('Clerk', 100), H('Manager', 500), H('Director', 10**9)
l1.next, l2.next = l2, l3
cor_code = '''abstract class Approver {
    Approver next;
    Approver setNext(Approver n) { next = n; return n; }
    void handle(int amt) {
        if (amt <= limit()) approve(amt);
        else if (next != null) next.handle(amt);
        else System.out.println("rejected");
    }
}'''
steps = []
for amt in (80, 300):
    log = []; l1.handle(amt, log)
    for ev, n, a in log:
        if ev == 'enter': steps.append(('void handle(int amt)', {'handler': n, 'amt': a}, None, f'{n}.handle({a}) is called.'))
        if ev == 'done': steps.append(('approve(amt)', {'handler': n, 'amt': a}, f'{n} approved {a}', f'{a} <= {n} limit, so {n} approves and the chain stops.'))
        if ev == 'pass': steps.append(('next.handle(amt)', {'handler': n, 'amt': a}, None, f'{a} is above {n} limit: pass to next.'))
MT(P70, SM, 'chain-of-responsibility', '⛓️', 'Chain of Responsibility', 'Pass a request along a chain of handlers until one handles it.',
 'Give several objects a chance to handle a request. The sender does not know which handler will act; each handler either handles or forwards.', 'Expense approval: clerk, manager, director.',
 'Handler interface with handle(req) and a next link. Concrete handlers decide: process, or call next.handle(req).', 'More than one object may handle a request, the handler is not known up front, or the set of handlers changes at runtime (middleware, logging levels, validation).', 'A request may fall off the end unhandled. Long chains are hard to debug.',
 [('C', 100, 60, 'Client', None, 110), ('A', 100, 190, 'Clerk', ['limit 100'], 130), ('B', 330, 190, 'Manager', ['limit 500'], 130), ('D', 560, 190, 'Director', ['no limit'], 130)],
 [('C', 'A', 'handle', False), ('A', 'B', 'next', False), ('B', 'D', 'next', False)],
 [('Client sends 300 to the first handler.', 'C:current', 'C-A:active'), ('Clerk cannot approve (limit 100): forwards.', 'A:compare', 'A-B:active'), ('Manager approves 300.', 'B:found', None)],
 TR('Approval chain trace (80 then 300)', cor_code, steps),
 'abstract class Approver {\n    Approver next;\n    Approver setNext(Approver n) { next = n; return n; }\n    abstract int limit();\n    void handle(int amt) {\n        if (amt <= limit()) System.out.println(getClass().getSimpleName() + " approves " + amt);\n        else if (next != null) next.handle(amt);\n        else System.out.println("rejected");\n    }\n}\nclass Clerk extends Approver { int limit() { return 100; } }\nclass Manager extends Approver { int limit() { return 500; } }\n// clerk.setNext(manager); clerk.handle(300);  -> Manager approves 300',
 py='class Approver:\n    def __init__(self, limit): self.limit, self.next = limit, None\n    def handle(self, amt):\n        if amt <= self.limit: return self\n        return self.next.handle(amt) if self.next else None')

# ---------------- 2. Mediator (real simulation)
class Room:
    def __init__(s): s.users = {}; s.log = []
    def send(s, frm, msg):
        for n, u in s.users.items():
            if n != frm: u.inbox.append(f'{frm}: {msg}'); s.log.append((frm, n))
class User:
    def __init__(s, n, room): s.n, s.room, s.inbox = n, room, []; room.users[n] = s
room = Room(); ann, bob, cy = User('Ann', room), User('Bob', room), User('Cy', room)
med_code = '''class ChatRoom {
    Map<String, User> users = new HashMap<>();
    void send(String from, String msg) {
        for (User u : users.values())
            if (!u.name.equals(from)) u.receive(from + ": " + msg);
    }
}
class User {
    void say(String msg) { room.send(name, msg); }
}'''
room.send('Ann', 'hi')
steps = [('void say', {'user': 'Ann', 'msg': 'hi'}, None, 'Ann calls say("hi"). She knows only the room, not Bob or Cy.'),
         ('room.send(name, msg)', {'from': 'Ann'}, None, 'The message goes to the mediator.'),
         ('for (User u', {'users': list(room.users)}, None, 'The mediator loops over all registered users.')]
for f, t in room.log: steps.append(('u.receive', {'to': t, 'inbox': list(room.users[t].inbox)}, f'{t} got: {room.users[t].inbox[-1]}', f'Mediator delivers to {t}. Ann is skipped.'))
MT(P70, SM, 'mediator', '📡', 'Mediator', 'Centralise how objects talk so they do not reference each other.',
 'Define an object that encapsulates how a set of objects interact. Colleagues talk only to the mediator, which turns many-to-many links into one-to-many.', 'Air traffic control: planes never talk to each other directly.',
 'Mediator interface; ConcreteMediator knows all colleagues; each Colleague holds a mediator reference and notifies it on events.', 'Many objects are tightly interconnected (chat rooms, dialog widgets, UI forms) and you want to reuse them separately.', 'The mediator can grow into a god object with all the logic.',
 [('A', 100, 70, 'Ann', None, 100), ('B', 100, 270, 'Bob', None, 100), ('Cy', 580, 170, 'Cy', None, 100), ('M', 340, 170, 'ChatRoom', ['+ send(from, msg)'], 170)],
 [('A', 'M', 'send', False), ('M', 'B', 'receive', True), ('M', 'Cy', 'receive', True)],
 [('Ann sends to the mediator only.', 'A:current M:active', 'A-M:active'), ('Mediator relays to the others.', 'M:found B:new Cy:new', 'M-B:active M-Cy:active')],
 TR('Chat room trace', med_code, steps),
 'interface Mediator { void send(String from, String msg); }\nclass ChatRoom implements Mediator {\n    Map<String, User> users = new HashMap<>();\n    public void send(String from, String msg) {\n        for (User u : users.values()) if (!u.name.equals(from)) u.receive(from + ": " + msg);\n    }\n}\nclass User {\n    String name; Mediator room;\n    void say(String m) { room.send(name, m); }\n    void receive(String m) { System.out.println(name + " got " + m); }\n}')

# ---------------- 3. Memento (real simulation)
class Editor:
    def __init__(s): s.text = ''
    def save(s): return s.text
    def restore(s, m): s.text = m
ed, hist, steps = Editor(), [], []
mem_code = '''class Editor {
    private String text = "";
    void type(String s) { text += s; }
    Memento save() { return new Memento(text); }
    void restore(Memento m) { text = m.state; }
}
// caretaker
history.push(editor.save());
editor.restore(history.pop());'''
for ch in 'abc':
    hist.append(ed.save()); ed.text += ch
    steps.append(('history.push(editor.save())', {'text': ed.text[:-1], 'history': list(hist)}, None, f'Before typing "{ch}", caretaker saves a snapshot {ed.text[:-1]!r}.'))
    steps.append(('void type', {'text': ed.text, 'history': list(hist)}, None, f'type("{ch}"): text becomes {ed.text!r}.'))
for _ in range(2):
    ed.restore(hist.pop())
    steps.append(('editor.restore(history.pop())', {'text': ed.text, 'history': list(hist)}, f'undo -> {ed.text!r}', f'Undo: pop snapshot, restore text to {ed.text!r}.'))
fr = steps
for s_ in fr: pass
MT(P70, SM, 'memento', '💾', 'Memento', 'Capture and restore an object state without breaking encapsulation.',
 'The originator creates an opaque snapshot (memento) of its internal state. A caretaker stores snapshots and hands them back for undo.', 'A save-game slot.',
 'Originator: save() / restore(m). Memento: immutable state holder. Caretaker: keeps the list of mementos, never looks inside.', 'Undo/redo, checkpoints, transactions rollback.', 'Many or large snapshots eat memory. Make the memento immutable and consider storing diffs.',
 [('O', 130, 80, 'Editor', ['- text', '+ save()', '+ restore(m)'], 190), ('M', 130, 260, 'Memento', ['- state (final)'], 170), ('Ca', 480, 170, 'History', ['- stack<Memento>'], 190)],
 [('O', 'M', 'creates', True), ('Ca', 'M', 'holds', False)],
 [('Editor creates a Memento of its state.', 'O:active M:new', 'O-M:active'), ('History stores it without opening it.', 'Ca:current', 'Ca-M:active'), ('restore(m) puts the state back.', 'O:found', 'O-M:active')],
 TR('Undo with snapshots', mem_code, fr),
 'class Editor {\n    private String text = "";\n    void type(String s) { text += s; }\n    Memento save() { return new Memento(text); }\n    void restore(Memento m) { text = m.state; }\n    static class Memento {\n        private final String state;\n        private Memento(String s) { state = s; }\n    }\n}\nDeque<Editor.Memento> history = new ArrayDeque<>();\nhistory.push(ed.save()); ed.type("a");\ned.restore(history.pop());   // undo',
 py='class Editor:\n    def __init__(self): self.text = ""\n    def save(self): return self.text      # immutable str\n    def restore(self, m): self.text = m')

# ---------------- 4. Visitor (real)
class Circle:
    def __init__(s, r): s.r = r
    def accept(s, v): return v.circle(s)
class Square:
    def __init__(s, a): s.a = a
    def accept(s, v): return v.square(s)
class Area:
    def circle(s, c): return round(math.pi * c.r ** 2, 2)
    def square(s, q): return q.a ** 2
vis_code = '''interface Shape { <R> R accept(Visitor<R> v); }
class Circle implements Shape {
    double r;
    public <R> R accept(Visitor<R> v) { return v.visitCircle(this); }
}
class Square implements Shape {
    double a;
    public <R> R accept(Visitor<R> v) { return v.visitSquare(this); }
}
class AreaVisitor implements Visitor<Double> {
    public Double visitCircle(Circle c) { return Math.PI * c.r * c.r; }
    public Double visitSquare(Square s) { return s.a * s.a; }
}'''
steps = []
for sh, nm, key, vk in ((Circle(1), 'Circle(r=1)', 'v.visitCircle(this)', 'return Math.PI * c.r'), (Square(2), 'Square(a=2)', 'v.visitSquare(this)', 'return s.a * s.a')):
    res = sh.accept(Area())
    steps.append((key, {'shape': nm, 'visitor': 'AreaVisitor'}, None, f'{nm}.accept(v) calls back the matching visit method (double dispatch).'))
    steps.append((vk, {'shape': nm, 'result': res}, f'{nm} area = {res}', f'AreaVisitor computes {res}.'))
MT(P70, SM, 'visitor', '🧳', 'Visitor', 'Add new operations to a class hierarchy without changing the classes.',
 'Move an operation into a separate visitor object. Each element has accept(visitor) that calls visitor.visitX(this). This is double dispatch: the call depends on both the element type and the visitor type.', 'A taxi driver (visitor) visiting different houses (elements) and acting differently at each.',
 'Visitor interface with one visit method per element class; elements implement accept; ConcreteVisitors implement operations (area, export, tax).', 'The element hierarchy is stable but you keep adding operations (AST processing, file system tree reports).', 'Adding a new element class forces changes in every visitor. It can break encapsulation by exposing internals.',
 [('S', 130, 60, '<<interface>> Shape', ['+ accept(v)'], 190), ('Ci', 80, 230, 'Circle', ['+ accept(v)'], 130), ('Sq', 260, 230, 'Square', ['+ accept(v)'], 130), ('V', 520, 60, '<<interface>> Visitor', ['+ visitCircle()', '+ visitSquare()'], 190), ('AV', 520, 250, 'AreaVisitor', None, 150)],
 [('Ci', 'S', '', True), ('Sq', 'S', '', True), ('AV', 'V', '', True), ('Ci', 'V', 'visitCircle', True)],
 [('Shapes know only the Visitor interface.', 'S:active V:active'), ('Circle.accept calls visitCircle(this).', 'Ci:current', 'Ci-V:active'), ('AreaVisitor holds the real operation.', 'AV:found')],
 TR('Double dispatch trace', vis_code, steps),
 'Shape s = new Circle(1);\ndouble area = s.accept(new AreaVisitor());   // 1st dispatch: accept (by Shape type)\n// 2nd dispatch inside accept: v.visitCircle(this) (by Visitor type)\n// Adding PerimeterVisitor needs no change to Circle or Square.',
 py='class Circle:\n    def __init__(self, r): self.r = r\n    def accept(self, v): return v.visit_circle(self)\nclass Area:\n    def visit_circle(self, c): return 3.14159 * c.r ** 2')

# ---------------- 5. Interpreter (real)
class Num:
    def __init__(s, v): s.v = v
    def ev(s, log, d): log.append((d, 'Num', s.v, s.v)); return s.v
class Op:
    def __init__(s, o, l, r): s.o, s.l, s.r = o, l, r
    def ev(s, log, d):
        a = s.l.ev(log, d + 1); b = s.r.ev(log, d + 1)
        v = a + b if s.o == '+' else a * b
        log.append((d, s.o, (a, b), v)); return v
tree = Op('+', Num(3), Op('*', Num(4), Num(2)))
log = []; tree.ev(log, 0)
int_code = '''interface Expr { int eval(); }
class Num implements Expr {
    int v;
    public int eval() { return v; }
}
class Add implements Expr {
    Expr l, r;
    public int eval() { return l.eval() + r.eval(); }
}
class Mul implements Expr {
    Expr l, r;
    public int eval() { return l.eval() * r.eval(); }
}'''
steps = []
for d, k, a, v in log:
    if k == 'Num': steps.append(('return v;', {'node': f'Num({a})', 'depth': d}, None, f'Leaf Num returns {v}.'))
    elif k == '+': steps.append(('return l.eval() + r.eval()', {'node': 'Add', 'l': a[0], 'r': a[1]}, f'Add = {v}', f'Add combines {a[0]} + {a[1]} = {v}.'))
    else: steps.append(('return l.eval() * r.eval()', {'node': 'Mul', 'l': a[0], 'r': a[1]}, f'Mul = {v}', f'Mul combines {a[0]} * {a[1]} = {v}.'))
MT(P70, SM, 'interpreter', '🔤', 'Interpreter (brief)', 'Represent a small grammar as a class tree and evaluate it.',
 'Each grammar rule becomes a class with an interpret/eval method. A sentence is parsed into a tree of these objects and evaluated recursively. It is the Composite pattern applied to a language.', 'Sheet music: symbols with rules, played by evaluating each one.',
 'AbstractExpression.eval(); TerminalExpression (numbers, variables); NonTerminalExpression (Add, Mul) holding child expressions.', 'A small, stable grammar: rule engines, simple formulas, search filters.', 'Large grammars give huge class counts and slow code. Use a parser generator instead.',
 [('E', 330, 50, 'Add (+)', None, 120), ('N3', 130, 190, 'Num 3', None, 100), ('M', 480, 190, 'Mul (*)', None, 110), ('N4', 380, 310, 'Num 4', None, 100), ('N2', 580, 310, 'Num 2', None, 100)],
 [('E', 'N3', '', False), ('E', 'M', '', False), ('M', 'N4', '', False), ('M', 'N2', '', False)],
 [('Expression 3 + 4 * 2 as a tree.', 'E:active'), ('Leaves return their value.', 'N3:found N4:found N2:found'), ('Mul evaluates first: 4*2 = 8.', 'M:found N4:visited N2:visited'), ('Add finishes: 3 + 8 = 11.', 'E:done')],
 TR('Evaluate 3 + 4 * 2', int_code, steps),
 'Expr e = new Add(new Num(3), new Mul(new Num(4), new Num(2)));\nSystem.out.println(e.eval());   // 11',
 py='class Num:\n    def __init__(s, v): s.v = v\n    def eval(s): return s.v\nclass Add:\n    def __init__(s, l, r): s.l, s.r = l, r\n    def eval(s): return s.l.eval() + s.r.eval()')

# ---------------- 6. Null Object (real)
class Logger:
    def log(s, m): return f'LOG {m}'
class NullLogger:
    def log(s, m): return None
def find_logger(name): return {'file': Logger()}.get(name, NullLogger())
nul_code = '''interface Logger { void log(String m); }
class FileLogger implements Logger {
    public void log(String m) { System.out.println("LOG " + m); }
}
class NullLogger implements Logger {
    public void log(String m) { }   // does nothing
}
Logger lg = find(name);
lg.log("start");'''
steps = []
for nm in ('file', 'none'):
    lg = find_logger(nm); res = lg.log('start')
    steps.append(('Logger lg = find(name)', {'name': nm, 'lg': type(lg).__name__}, None, f'find("{nm}") returns a {type(lg).__name__}, never null.'))
    steps.append(('lg.log("start")', {'lg': type(lg).__name__}, res, 'Caller uses it with no null check.' + (' It prints.' if res else ' Nothing happens, safely.')))
MT(P70, SM, 'null-object', '🫥', 'Null Object', 'Use a do-nothing object instead of null.',
 'Provide an object that implements the interface with neutral behaviour. Callers stop checking for null because a valid object always exists.', 'A dummy phone line that just stays silent.',
 'Interface; RealObject; NullObject with empty or default implementations; the factory/lookup returns NullObject when nothing is found.', 'Optional collaborators (logger, discount, listener) where "do nothing" is a sensible default.', 'It can hide bugs by silently ignoring a missing dependency. Do not use when absence must be an error.',
 [('I', 330, 50, '<<interface>> Logger', ['+ log(m)'], 190), ('R', 160, 230, 'FileLogger', None, 150), ('N', 500, 230, 'NullLogger', ['log: no-op'], 150), ('Cl', 330, 150, 'Client', None, 100)],
 [('R', 'I', '', True), ('N', 'I', '', True), ('Cl', 'I', 'uses', False)],
 [('Client depends on Logger only.', 'Cl:active I:active'), ('Real logger when configured.', 'R:found', 'R-I:active'), ('Null logger otherwise: no if (lg != null).', 'N:found', 'N-I:active')],
 TR('Real vs null logger', nul_code, steps),
 'Logger lg = config.has("log") ? new FileLogger() : new NullLogger();\nlg.log("start");   // no null check needed\n// Java alternative for return values: Optional<T>',
 py='class NullLogger:\n    def log(self, m): pass')

# ---------------- 7. Bridge (real)
class Raster:
    def dot(s, x): return f'raster({x})'
class Vector:
    def dot(s, x): return f'vector({x})'
class Shp:
    def __init__(s, name, r): s.name, s.r = name, r
    def draw(s): return f'{s.name}:' + s.r.dot(s.name)
br_code = '''interface Renderer { String draw(String what); }
class Raster implements Renderer { public String draw(String w) { return "raster(" + w + ")"; } }
class Vector implements Renderer { public String draw(String w) { return "vector(" + w + ")"; } }
abstract class Shape {
    protected Renderer r;
    Shape(Renderer r) { this.r = r; }
    abstract String draw();
}
class Circle extends Shape {
    String draw() { return r.draw("circle"); }
}'''
steps = []
for rn, rr in (('Raster', Raster()), ('Vector', Vector())):
    s = Shp('circle', rr); out = s.draw()
    steps.append(('Circle extends Shape', {'shape': 'Circle', 'renderer': rn}, None, f'Circle is built with a {rn} renderer (chosen at runtime).'))
    steps.append(('return r.draw("circle")', {'shape': 'Circle', 'renderer': rn}, out, f'Circle delegates drawing to the {rn} implementation.'))
MT(P70, SM, 'bridge', '🌉', 'Bridge', 'Separate an abstraction from its implementation so both can vary.',
 'Split a class that varies in two dimensions into two hierarchies joined by composition. The abstraction holds a reference to an implementor interface.', 'A remote control (abstraction) works with any TV brand (implementation).',
 'Abstraction has an Implementor field; RefinedAbstractions extend it; ConcreteImplementors implement the Implementor interface.', 'You face a class explosion like Circle x Raster, Circle x Vector, Square x Raster, ... (M x N classes become M + N).', 'Extra indirection. Do not use when only one dimension varies.',
 [('Sh', 150, 70, 'Shape', ['# r: Renderer', '+ draw()'], 190), ('Ci', 150, 250, 'Circle', None, 130), ('Re', 510, 70, '<<interface>> Renderer', ['+ draw(what)'], 200), ('Ra', 420, 250, 'Raster', None, 110), ('Ve', 600, 250, 'Vector', None, 100)],
 [('Ci', 'Sh', '', False), ('Sh', 'Re', 'bridge', False), ('Ra', 'Re', '', True), ('Ve', 'Re', '', True)],
 [('Two separate hierarchies.', 'Sh:active Re:active'), ('The bridge is the Renderer field.', 'Sh:current', 'Sh-Re:active'), ('Any shape combines with any renderer.', 'Ci:found Ra:found Ve:found')],
 TR('Same shape, two renderers', br_code, steps),
 'Shape s = new Circle(new VectorRenderer());\ns.draw();   // 2 shapes x 2 renderers = 4 combos from 4 classes, not 4 subclasses per combo',
 py='class Circle:\n    def __init__(self, renderer): self.r = renderer\n    def draw(self): return self.r.draw("circle")')

# ---------------- 8. Flyweight (real)
class TreeType:
    created = 0
    def __init__(s, n, color): s.n, s.color = n, color; TreeType.created += 1
cache = {}
def tt(n, c):
    if (n, c) not in cache: cache[(n, c)] = TreeType(n, c)
    return cache[(n, c)]
fw_code = '''class TreeType {            // flyweight: shared, immutable
    final String name, color;
}
class TreeFactory {
    static Map<String, TreeType> cache = new HashMap<>();
    static TreeType get(String n, String c) {
        return cache.computeIfAbsent(n + c, k -> new TreeType(n, c));
    }
}
class Tree { int x, y; TreeType type; }   // extrinsic state per tree'''
steps = []
for i, (n, c) in enumerate([('Oak', 'green'), ('Pine', 'dark'), ('Oak', 'green'), ('Oak', 'green')]):
    before = TreeType.created; t = tt(n, c); hit = TreeType.created == before
    steps.append(('static TreeType get', {'request': f'{n}/{c}', 'cache size': len(cache), 'TreeType objects': TreeType.created}, None,
                  f'Tree #{i+1} asks for {n}/{c}: ' + ('cache HIT, reuse the shared object.' if hit else 'cache MISS, create it once.')))
MT(P70, SM, 'flyweight', '🪶', 'Flyweight', 'Share common state between many objects to save memory.',
 'Split object state into intrinsic (shared, immutable) and extrinsic (unique per use, passed in or stored outside). A factory hands out shared flyweights.', 'Fonts: one glyph shape reused for every letter A on a page.',
 'Flyweight (immutable intrinsic data); FlyweightFactory with a cache; Context objects hold extrinsic state plus a flyweight reference.', 'Huge numbers of similar objects (trees in a game, characters in a document, particles).', 'Shared objects must be immutable. More complex code, trades CPU for memory. Java Integer cache and String pool are examples.',
 [('F', 130, 70, 'TreeFactory', ['- cache', '+ get(name,color)'], 200), ('FW', 480, 70, 'TreeType', ['name, color', '(shared)'], 150), ('T1', 100, 260, 'Tree (x,y)', None, 140), ('T2', 330, 260, 'Tree (x,y)', None, 140), ('T3', 560, 260, 'Tree (x,y)', None, 140)],
 [('F', 'FW', 'creates', True), ('T1', 'FW', '', False), ('T2', 'FW', '', False), ('T3', 'FW', '', False)],
 [('Factory keeps one TreeType per kind.', 'F:active FW:new'), ('Thousands of Tree objects point to the same TreeType.', 'T1:current T2:current T3:current', 'T1-FW:active T2-FW:active T3-FW:active')],
 TR('Cache hits and misses', fw_code, steps),
 'TreeType oak = TreeFactory.get("Oak", "green");\nTree t1 = new Tree(10, 20, oak);\nTree t2 = new Tree(50, 90, oak);   // same TreeType object\nSystem.out.println(t1.type == t2.type);   // true',
 py='cache = {}\ndef get_type(n, c):\n    return cache.setdefault((n, c), TreeType(n, c))')

# ---------------- 9. Object Pool (real)
class Pool:
    def __init__(s, n): s.free = [f'C{i+1}' for i in range(n)]; s.used = []
    def acquire(s):
        if not s.free: return None
        c = s.free.pop(0); s.used.append(c); return c
    def release(s, c): s.used.remove(c); s.free.append(c)
pool = Pool(2)
pl_code = '''class Pool {
    private final Deque<Conn> free = new ArrayDeque<>();
    Pool(int n) { for (int i = 1; i <= n; i++) free.add(new Conn("C" + i)); }
    synchronized Conn acquire() {
        return free.poll();          // null if empty
    }
    synchronized void release(Conn c) { free.add(c); }
}'''
def lists(p): return None
steps = []
def snap(k, note, out=None):
    steps.append((k, {'free': list(pool.free), 'in use': list(pool.used)}, out, note))
snap('Pool(int n)', 'Pool starts with 2 ready connections.')
a = pool.acquire(); snap('free.poll()', f'Client A acquires {a}.')
b = pool.acquire(); snap('free.poll()', f'Client B acquires {b}.')
c = pool.acquire(); snap('free.poll()', 'Client C acquires: pool is empty, gets null (or must wait).', 'C waits / null')
pool.release(a); snap('free.add(c)', f'A releases {a}; it is reusable.')
c = pool.acquire(); snap('free.poll()', f'C now acquires {c}.')
MT(P70, SM, 'object-pool', '🏊', 'Object Pool', 'Reuse expensive objects instead of creating and destroying them.',
 'Keep a set of initialised objects ready. Clients borrow one, use it, then return it. Good when creation is costly (DB connections, threads, buffers).', 'A bike-share station: take a bike, return it for the next rider.',
 'Pool with free and in-use collections; acquire() and release(); optional max size, timeout and reset-on-return.', 'Creation is expensive and objects are used briefly: connection pools, thread pools.', 'Must be thread-safe. Reset state on release. Leaked (never released) objects drain the pool. Do not pool cheap objects.',
 [('P', 330, 60, 'Pool', ['- free, inUse', '+ acquire()', '+ release(c)'], 200), ('C1', 130, 250, 'Conn C1', None, 120), ('C2', 330, 250, 'Conn C2', None, 120), ('Cl', 540, 250, 'Client', None, 110)],
 [('P', 'C1', 'owns', False), ('P', 'C2', 'owns', False), ('Cl', 'P', 'acquire/release', True)],
 [('Pool owns pre-built connections.', 'P:active C1:new C2:new'), ('Client acquires C1.', 'Cl:current C1:active', 'Cl-P:active'), ('Client releases it back.', 'C1:done', 'Cl-P:active')],
 TR('Acquire and release', pl_code, steps),
 'class Pool {\n    private final BlockingQueue<Conn> free;\n    Pool(int n) { free = new ArrayBlockingQueue<>(n); for (int i = 0; i < n; i++) free.add(new Conn()); }\n    Conn acquire() throws InterruptedException { return free.take(); }   // blocks when empty\n    void release(Conn c) { c.reset(); free.add(c); }\n}\n// try { use(c) } finally { pool.release(c); }',
 py='from queue import Queue\nclass Pool:\n    def __init__(self, n):\n        self.q = Queue()\n        for i in range(n): self.q.put(Conn(i))\n    def acquire(self): return self.q.get()\n    def release(self, c): self.q.put(c)')

# ---------------- 10. Dependency Injection (real)
class Smtp:
    def send(s, to): return f'smtp -> {to}'
class FakeMail:
    def __init__(s): s.sent = []
    def send(s, to): s.sent.append(to); return f'fake recorded {to}'
class Signup:
    def __init__(s, mail): s.mail = mail
    def run(s, to): return s.mail.send(to)
di_code = '''interface Mailer { String send(String to); }
class SmtpMailer implements Mailer { ... }
class FakeMailer implements Mailer { ... }
class SignupService {
    private final Mailer mailer;
    SignupService(Mailer mailer) { this.mailer = mailer; }
    String run(String to) { return mailer.send(to); }
}
new SignupService(new SmtpMailer());   // production
new SignupService(new FakeMailer());   // test'''
steps = []
for nm, m in (('SmtpMailer', Smtp()), ('FakeMailer', FakeMail())):
    svc = Signup(m); out = svc.run('a@x.com')
    steps.append(('SignupService(Mailer mailer)', {'injected': nm}, None, f'The composition root builds SignupService with {nm}.'))
    steps.append(('return mailer.send(to)', {'injected': nm}, out, 'The service calls the interface and never names a concrete class.'))
MT(P70, SM, 'dependency-injection', '💉', 'Dependency Injection', 'Hand a class its collaborators instead of letting it create them.',
 'A class receives dependencies from outside (constructor, setter or method) rather than calling new. It is the practical way to apply the Dependency Inversion Principle.', 'A cook is given ingredients instead of growing them.',
 'Service depends on an interface; a composition root (or a container like Spring) creates concrete objects and wires them in.', 'You want testable code, swappable implementations and loose coupling.', 'Prefer constructor injection (immutable, required deps explicit). Too many constructor args signal an SRP problem. Containers add magic, so avoid service locators.',
 [('S', 150, 70, 'SignupService', ['- mailer: Mailer'], 200), ('M', 480, 70, '<<interface>> Mailer', ['+ send(to)'], 190), ('A', 400, 250, 'SmtpMailer', None, 140), ('B', 600, 250, 'FakeMailer', None, 110), ('Co', 150, 250, 'Composition root', ['wires objects'], 190)],
 [('S', 'M', 'uses', False), ('A', 'M', '', True), ('B', 'M', '', True), ('Co', 'S', 'injects', True)],
 [('Service knows only the interface.', 'S:active M:active', 'S-M:active'), ('Root injects SmtpMailer in production.', 'Co:current A:found', 'Co-S:active'), ('Tests inject FakeMailer: no real emails.', 'B:found')],
 TR('Swap implementations', di_code, steps),
 'class SignupService {\n    private final Mailer mailer;\n    SignupService(Mailer mailer) { this.mailer = mailer; }   // constructor injection\n}\n// Bad: private Mailer mailer = new SmtpMailer();  // hard-wired, untestable\n// Spring: @Service class SignupService { SignupService(Mailer m) {...} }',
 py='class SignupService:\n    def __init__(self, mailer):\n        self.mailer = mailer')

# ---------------- UML class diagram notation
P70.append(T('uml-class-diagram', SU, '📐', 'UML Class Diagram Notation', 'Read and draw the boxes and arrows used to describe class designs.',
 [('The class box', 'Three compartments: name, attributes, methods. Visibility marks: + public, - private, # protected, ~ package. Static members are underlined, abstract names italic. Format: name: Type and method(args): Return.', 'A blueprint card.'),
  ('Relationship arrows', 'Inheritance: solid line, hollow triangle to the parent. Realization: dashed line, hollow triangle to the interface. Association: plain line or open arrow. Dependency: dashed open arrow. Aggregation: hollow diamond at the whole. Composition: filled diamond at the whole.'),
  ('Multiplicity and roles', 'Numbers at line ends: 1, 0..1, *, 1..*. Example: Order 1 ---- * OrderLine means one order has many lines. Role names (items, owner) label the ends.'),
  ('Stereotypes', '<<interface>>, <<abstract>>, <<enumeration>> go above the name. Notes and constraints go in braces like {unique}.')],
 [D('Notation in one picture', [('I', 130, 50, '<<interface>> Payable', ['+ pay(amt: int): void'], 210), ('A', 130, 190, 'Account', ['- balance: int', '# id: String', '+ pay(amt: int)', '+ static count: int'], 210), ('Sv', 500, 190, 'Savings', ['- rate: double'], 160), ('O', 500, 50, 'Owner', ['- name: String'], 160), ('L', 330, 320, 'Logger', None, 110)],
    [('A', 'I', 'realizes', True), ('Sv', 'A', 'extends', False), ('A', 'O', '1 .. 0..*', False), ('A', 'L', 'uses', True, True)],
    [('A class box: name, attributes, methods with visibility.', 'A:active'), ('Account realizes the interface (dashed, hollow triangle).', 'I:found A:active', 'A-I:active'), ('Savings inherits Account (solid, hollow triangle).', 'Sv:found', 'Sv-A:active'), ('Association with multiplicity: one Owner, many Accounts.', 'O:found', 'A-O:active'), ('Dependency: dashed arrow, short-lived use.', 'L:found', 'A-L:active')], vb=(680, 380)),
  TB('Arrow cheat table', [('Structural links: inheritance, realization.', [('Relationships', ['Relation', 'Line', 'Meaning', 'In code'], [['Inheritance', 'solid + hollow triangle', 'is-a', 'class B extends A'], ['Realization', 'dashed + hollow triangle', 'implements', 'class B implements I'], ['Association', 'solid line', 'has a reference', 'field of type A'], ['Aggregation', 'hollow diamond', 'has-a, parts live on', 'list passed in'], ['Composition', 'filled diamond', 'owns, dies together', 'created inside'], ['Dependency', 'dashed arrow', 'uses briefly', 'parameter or local']], {0: 'found', 1: 'found'})]), ('Object links: association, aggregation, composition, dependency.', [('Relationships', ['Relation', 'Line', 'Meaning', 'In code'], [['Inheritance', 'solid + hollow triangle', 'is-a', 'class B extends A'], ['Realization', 'dashed + hollow triangle', 'implements', 'class B implements I'], ['Association', 'solid line', 'has a reference', 'field of type A'], ['Aggregation', 'hollow diamond', 'has-a, parts live on', 'list passed in'], ['Composition', 'filled diamond', 'owns, dies together', 'created inside'], ['Dependency', 'dashed arrow', 'uses briefly', 'parameter or local']], {2: 'active', 3: 'active', 4: 'active', 5: 'active'})])])],
 [E('Class to UML', java='class Account implements Payable {\n    private int balance;          // - balance: int\n    protected String id;          // # id: String\n    public static int count;      // + count: int (underlined)\n    public void pay(int amt) { }  // + pay(amt: int): void\n}\nclass Savings extends Account { }   // Savings --|> Account', explain='Each field and method maps to one line in the box. extends becomes a solid arrow, implements a dashed arrow.')],
 ['Name, attributes, methods; +, -, #, ~ for visibility.', 'Hollow triangle = inheritance/realization; diamonds = whole-part.', 'Draw dependencies sparingly or the diagram turns to spaghetti.'], ['Mixing up aggregation (hollow) and composition (filled).']))

# ---------------- Concurrency basics (real interleaving)
def race():
    shared = {'c': 0}; log = []
    regs = {'A': None, 'B': None}
    sched = [('A', 'read'), ('B', 'read'), ('A', 'write'), ('B', 'write')]
    for t, op in sched:
        if op == 'read': regs[t] = shared['c']
        else: shared['c'] = regs[t] + 1
        log.append((t, op, dict(regs), shared['c']))
    return log
rc_code = '''class Counter {
    int count = 0;
    void inc() {
        int tmp = count;     // read
        count = tmp + 1;     // write
    }
}'''
steps = []
for t, op, regs, c in race():
    steps.append(('int tmp = count' if op == 'read' else 'count = tmp + 1', {'thread': t, 'tmpA': regs['A'], 'tmpB': regs['B'], 'count': c}, None,
                  f'Thread {t} ' + (f'reads count and sees {regs[t]}.' if op == 'read' else f'writes count = {regs[t]}+1 = {c}.') + (' Lost update: final is 1, not 2!' if (t == 'B' and op == 'write') else '')))
sing2 = '''class Config {
    private static volatile Config inst;
    private Config() { }
    static Config get() {
        Config r = inst;
        if (r == null) {
            synchronized (Config.class) {
                r = inst;
                if (r == null) inst = r = new Config();
            }
        }
        return r;
    }
}'''
P70.append(T('concurrency-basics', SU, '🧵', 'Concurrency Basics & Thread-Safe Singleton', 'Why shared mutable state breaks under threads, and the tools that fix it.',
 [('Race condition', 'When two threads read-modify-write shared data without coordination, one update can overwrite the other. count++ is three steps (read, add, write), not one atomic step.', 'Two people editing one document copy and both saving.'),
  ('Tools', 'synchronized (mutual exclusion and visibility), volatile (visibility and ordering, no atomicity), AtomicInteger (lock-free atomic ops), ReentrantLock (explicit locks), concurrent collections.'),
  ('Safe by design', 'Immutable objects are always thread-safe. Prefer confinement (no sharing), immutability, then locks. Keep critical sections small; always lock in a consistent order to avoid deadlock.'),
  ('Thread-safe Singleton', 'Lazy creation is a race: two threads may both see null. Fix with the holder idiom, an enum, or double-checked locking with a volatile field. volatile stops another thread seeing a half-constructed object.')],
 [TR('Lost update on count++', rc_code, steps), TR('Double-checked locking (safe)', sing2, [
   ('static Config get()', {'T1': 'enter', 'T2': 'enter'}, None, 'Two threads call get() at the same moment, inst is null.'),
   ('if (r == null)', {'T1': 'null', 'T2': 'null'}, None, 'Both pass the first, unlocked check.'),
   ('synchronized', {'lock holder': 'T1'}, None, 'T1 takes the lock; T2 blocks.'),
   ('inst = r = new Config()', {'inst': '->Config#1'}, None, 'T1 re-checks inside the lock and creates the single instance (volatile write).'),
   ('r = inst;', {'lock holder': 'T2', 'inst': '->Config#1'}, None, 'T2 gets the lock later and re-reads inst: not null now.'),
   ('return r;', {'T1': '->Config#1', 'T2': '->Config#1'}, None, 'Both threads return the same object.')])],
 [E('Fixing the counter', java='class Counter {\n    private final AtomicInteger count = new AtomicInteger();\n    void inc() { count.incrementAndGet(); }      // atomic\n}\nclass Counter2 {\n    private int count;\n    synchronized void inc() { count++; }         // mutual exclusion\n}\n// Simplest thread-safe singleton:\nenum Registry { INSTANCE }', explain='Either make the read-modify-write atomic or guard it with one lock.'),
  E('Holder idiom', java='class Logger {\n    private Logger() { }\n    private static class Holder { static final Logger I = new Logger(); }\n    static Logger get() { return Holder.I; }   // JVM class init is thread-safe and lazy\n}')],
 ['count++ is not atomic.', 'volatile gives visibility, not atomicity.', 'Prefer immutability, then atomics, then locks.', 'Singleton: enum or holder idiom first; DCL needs volatile.'],
 ['Locking different locks in different orders gives deadlock.', 'Synchronizing getInstance() fully works but is slow.']))

# ================= PRACTICE (file 80)
def PT(id, emoji, title, summ, concepts, nodes, edges, dsteps, trace, java, py=None, w=160, vb=(700, 380), extra=None):
    vis = [D(title + ' class diagram', nodes, edges, dsteps, vb=vb, w=w)] + ([trace] if trace else []) + (extra or [])
    P80.append(T(id, SP, emoji, title, summ, concepts, vis, [E(title + ' skeleton', java=java, py=py)],
        ['Start from requirements, find nouns (classes) and verbs (methods).', 'Prefer interfaces + composition; apply the pattern named here.', 'Keep the dry run in mind: trace one scenario end to end.']))

# --- Vending machine (State)
class VM:
    def __init__(s): s.state, s.credit, s.stock = 'Idle', 0, {'A1': 2}; s.out = []
    def insert(s, c):
        if s.state in ('Idle', 'HasMoney'): s.credit += c; s.state = 'HasMoney'
    def select(s, code, price=30):
        if s.state != 'HasMoney': return 'ignored'
        if s.stock[code] == 0: return 'sold out'
        if s.credit < price: return f'need {price - s.credit} more'
        s.state = 'Dispensing'; s.stock[code] -= 1; s.credit -= price; s.state = 'Idle'
        r = s.credit; s.credit = 0; return f'dispensed {code}, change {r}'
vm = VM(); vm_code = '''class VendingMachine {
    State state = new Idle();
    void insertCoin(int c) { state.insert(this, c); }
    void select(String code) { state.select(this, code); }
}
class Idle implements State {
    public void insert(VendingMachine m, int c) { m.credit += c; m.setState(new HasMoney()); }
    public void select(VendingMachine m, String code) { /* ignore */ }
}
class HasMoney implements State {
    public void select(VendingMachine m, String code) {
        if (m.credit >= price(code)) m.dispense(code);
    }
}'''
steps = [('State state = new Idle()', {'state': vm.state, 'credit': vm.credit}, None, 'Machine starts Idle.')]
vm.select('A1'); steps.append(('public void select(VendingMachine m, String code) { /* ignore */ }', {'state': vm.state, 'credit': vm.credit}, 'select ignored', 'Pressing select in Idle does nothing: the state object decides.'))
vm.insert(20); steps.append(('m.credit += c', {'state': vm.state, 'credit': vm.credit}, None, 'Insert 20: credit 20, state changes to HasMoney.'))
r = vm.select('A1'); steps.append(('if (m.credit >= price(code))', {'state': vm.state, 'credit': vm.credit}, f'select A1 -> {r}', 'Price is 30 but credit is 20: not enough, stay in HasMoney.'))
vm.insert(20); steps.append(('m.credit += c', {'state': vm.state, 'credit': vm.credit}, None, 'Insert 20 more: credit 40.'))
r = vm.select('A1'); steps.append(('m.dispense(code)', {'state': vm.state, 'credit': vm.credit, 'stock A1': vm.stock['A1']}, f'select A1 -> {r}', 'Credit 40 >= 30: dispense, return change 10, back to Idle.'))
PT('vending-machine', '🥤', 'Vending Machine', 'Model a machine whose behaviour depends on its state: idle, has money, dispensing.',
 [('Requirements', 'Insert coins, select a product, dispense and return change, handle sold out and cancel.'),
  ('Classes', 'VendingMachine (context), State interface with Idle, HasMoney, Dispensing, Inventory with Slots, Product, Coin.'),
  ('Pattern', 'State pattern removes giant if/else on a status flag: each state class handles every action in its own way.'),
  ('Extras', 'Add OutOfService state, refund on cancel, and a Strategy for payment (coin, card).')],
 [('M', 330, 40, 'VendingMachine', ['- state: State', '- credit: int', '+ insert(c)', '+ select(code)'], 230), ('S', 330, 170, '<<interface>> State', ['+ insert()', '+ select()'], 200), ('I', 100, 300, 'Idle', None, 110), ('H', 330, 300, 'HasMoney', None, 120), ('D', 560, 300, 'Dispensing', None, 130), ('In', 100, 110, 'Inventory', ['- slots'], 140)],
 [('M', 'S', 'state', False), ('I', 'S', '', True), ('H', 'S', '', True), ('D', 'S', '', True), ('M', 'In', 'has', False)],
 [('Machine delegates every action to its current State.', 'M:active S:active', 'M-S:active'), ('Idle: waits for coins.', 'I:found'), ('HasMoney: allows select.', 'H:found'), ('Dispensing: releases item, then back to Idle.', 'D:found')],
 TR('Vending machine scenario', vm_code, steps),
 'interface State { void insert(VendingMachine m, int c); void select(VendingMachine m, String code); }\nclass VendingMachine {\n    State state = new Idle(); int credit; Inventory inv;\n    void setState(State s) { state = s; }\n    void dispense(String code) { inv.take(code); credit -= price(code); /* return change */ setState(new Idle()); }\n}')

# --- Snake and ladder (real)
snakes, ladders = {14: 4, 19: 8}, {3: 12, 9: 18}
def sl_play(dice):
    pos, log = 1, []
    for d in dice:
        n = pos + d; why = 'move'
        if n > 20: n = pos; why = 'overshoot'
        elif n in snakes: n = snakes[n]; why = 'snake'
        elif n in ladders: n = ladders[n]; why = 'ladder'
        log.append((d, pos, n, why)); pos = n
    return log
sl_code = '''class Board {
    int size = 20;
    Map<Integer,Integer> jumps = new HashMap<>();   // snakes and ladders
    int next(int pos, int dice) {
        int n = pos + dice;
        if (n > size) return pos;
        return jumps.getOrDefault(n, n);
    }
}
class Player { String name; int pos = 1; }
// loop: p.pos = board.next(p.pos, dice.roll());'''
steps = []
for d, p, n, why in sl_play([2, 1, 5, 6, 5, 6]):
    steps.append(('int n = pos + dice', {'dice': d, 'from': p, 'to': n, 'event': why}, f'{p} + {d} -> {n} ({why})',
                  {'move': f'Move {p} + {d} lands on {n}, a normal square.', 'ladder': f'{p} + {d} lands on a ladder base: climb to {n}.', 'snake': f'{p} + {d} lands on a snake head: slide to {n}.', 'overshoot': f'{p} + {d} is past 20: stay on {p}.'}[why]))
PT('snake-and-ladder', '🐍', 'Snake and Ladder', 'Design the board game with players, dice and jumps; the win rule is reaching the last square.',
 [('Requirements', 'N players, board of 100 cells (20 in the demo), snakes move down, ladders move up, dice 1..6, first to land exactly on the last cell wins.'),
  ('Classes', 'Game, Board (jump map), Player, Dice (strategy: one die, two dice, loaded for tests), Snake and Ladder can both be a Jump(start, end).'),
  ('Design tip', 'Treat snakes and ladders as one concept: a Jump. Inject Dice so tests are deterministic.'),
  ('Flow', 'Take turn, roll, compute target, apply overshoot rule, apply jump, check win, next player.')],
 [('G', 330, 40, 'Game', ['- players: Queue', '+ play()'], 190), ('B', 120, 180, 'Board', ['- size', '- jumps: Map', '+ next(pos, d)'], 190), ('P', 540, 180, 'Player', ['- name', '- pos'], 150), ('Di', 330, 180, '<<interface>> Dice', ['+ roll()'], 150), ('J', 120, 320, 'Jump', ['start, end'], 130)],
 [('G', 'B', 'has', False), ('G', 'P', '1..*', False), ('G', 'Di', 'uses', True), ('B', 'J', '*', False)],
 [('Game owns the loop.', 'G:active'), ('Board decides where a move ends.', 'B:found J:found', 'B-J:active'), ('Dice is injectable.', 'Di:found')],
 TR('One player, fixed dice (board 20; snakes 14->4, 19->8; ladders 3->12, 9->18)', sl_code, steps),
 'interface Dice { int roll(); }\nclass Game {\n    Deque<Player> q; Board board; Dice dice;\n    Player play() {\n        while (true) {\n            Player p = q.poll();\n            p.pos = board.next(p.pos, dice.roll());\n            if (p.pos == board.size) return p;\n            q.add(p);\n        }\n    }\n}')

# --- Splitwise (real)
def settle(bal):
    cr = sorted([(v, k) for k, v in bal.items() if v > 0], reverse=True); db = sorted([(-v, k) for k, v in bal.items() if v < 0], reverse=True)
    cr = [list(x) for x in cr]; db = [list(x) for x in db]; tx = []
    while cr and db:
        a = min(cr[0][0], db[0][0]); tx.append((db[0][1], cr[0][1], a)); cr[0][0] -= a; db[0][0] -= a
        if cr[0][0] == 0: cr.pop(0)
        if db[0][0] == 0: db.pop(0)
    return tx
bal = {'Ann': 0, 'Bob': 0, 'Cy': 0}
exp = [('Ann', 90, ['Ann', 'Bob', 'Cy']), ('Bob', 30, ['Bob', 'Cy'])]
sw_steps = [('Start: nobody owes anything.', [('Balances (+ is owed to you)', ['Person', 'Net'], [[k, v] for k, v in bal.items()], {})])]
for p, amt, who in exp:
    share = amt // len(who); bal[p] += amt
    for w_ in who: bal[w_] -= share
    sw_steps.append((f'{p} paid {amt} split equally among {len(who)}: each owes {share}. {p} gets +{amt}, every participant gets -{share}.', [('Balances (+ is owed to you)', ['Person', 'Net'], [[k, v] for k, v in bal.items()], {i: ('found' if v > 0 else 'error') for i, (k, v) in enumerate(bal.items()) if v})]))
tx = settle(bal)
sw_steps.append(('Simplify: match biggest debtor with biggest creditor. ' + '; '.join(f'{a} pays {b} {c}' for a, b, c in tx) + '. Fewer transactions than the raw expenses.', [('Balances', ['Person', 'Net'], [[k, v] for k, v in bal.items()], {}), ('Settlements', ['From', 'To', 'Amount'], [[a, b, c] for a, b, c in tx], {0: 'done', 1: 'done'} if len(tx) > 1 else {0: 'done'})]))
PT('splitwise', '💸', 'Splitwise (Expense Sharing)', 'Track shared expenses, keep a balance per person, and simplify debts.',
 [('Requirements', 'Users, groups, expenses with a payer and participants, split types (equal, exact, percent), per-user balances, simplify debts.'),
  ('Classes', 'User, Group, Expense (abstract) with EqualExpense, ExactExpense, PercentExpense; Split; BalanceSheet; ExpenseService.'),
  ('Pattern', 'Strategy or Factory for split types: each computes the amount owed by each participant. Validate that shares sum to the total.'),
  ('Balances', 'Keep one net number per user: paid minus owed. Simplify by repeatedly matching the largest debtor with the largest creditor (greedy, at most n-1 transfers). Use integer cents or BigDecimal, never double.')],
 [('S', 330, 40, 'ExpenseService', ['+ addExpense(e)', '+ balances()', '+ simplify()'], 220), ('E', 130, 180, 'Expense', ['- payer', '- amount', '- splits'], 180), ('Sp', 530, 180, '<<interface>> SplitStrategy', ['+ compute(amt, users)'], 230), ('U', 130, 320, 'User', ['- id, name'], 140), ('Eq', 440, 320, 'EqualSplit', None, 120), ('Pc', 610, 320, 'PercentSplit', None, 120)],
 [('S', 'E', '*', False), ('E', 'Sp', 'uses', False), ('E', 'U', 'payer, *', False), ('Eq', 'Sp', '', True), ('Pc', 'Sp', '', True)],
 [('Service stores expenses.', 'S:active E:found'), ('Each expense picks a split strategy.', 'Sp:found', 'E-Sp:active'), ('Equal or percent implement it.', 'Eq:new Pc:new')],
 TB('Balances after two expenses', sw_steps),
 'class ExpenseService {\n    Map<User, Long> net = new HashMap<>();   // cents\n    void add(Expense e) {\n        net.merge(e.payer, e.amount, Long::sum);\n        e.splitStrategy.compute(e.amount, e.users)\n            .forEach((u, owed) -> net.merge(u, -owed, Long::sum));\n    }\n}',
 py='def add(net, payer, amt, users):\n    share = amt // len(users)\n    net[payer] += amt\n    for u in users: net[u] -= share')

# --- LRU cache (real)
class LRU:
    def __init__(s, cap): s.cap, s.d = cap, OrderedDict()
    def get(s, k):
        if k not in s.d: return -1
        s.d.move_to_end(k); return s.d[k]
    def put(s, k, v):
        ev = None
        if k in s.d: s.d.move_to_end(k)
        elif len(s.d) == s.cap: ev = s.d.popitem(last=False)[0]
        s.d[k] = v; return ev
lru_code = '''class LRUCache {
    int cap; Map<Integer, Node> map = new HashMap<>();
    Node head, tail;                       // dummy ends of a doubly linked list
    int get(int k) {
        Node n = map.get(k);
        if (n == null) return -1;
        moveToFront(n);                    // most recent
        return n.val;
    }
    void put(int k, int v) {
        if (map.containsKey(k)) { update(k, v); moveToFront(map.get(k)); return; }
        if (map.size() == cap) map.remove(removeLast().key);   // evict LRU
        addFront(new Node(k, v));
    }
}'''
lc = LRU(2); steps = []
def lv(k, note, out=None, vars_=None):
    pass
ops = [('put', 1, 'A'), ('put', 2, 'B'), ('get', 1, None), ('put', 3, 'C'), ('get', 2, None), ('put', 4, 'D')]
for op, k, v in ops:
    if op == 'put':
        had = k in lc.d; ev = lc.put(k, v)
        key = 'addFront(new Node(k, v))' if not ev else 'map.remove(removeLast().key)'
        note = f'put({k},{v}): ' + (f'cache full, evict least recent key {ev}, then add front.' if ev else 'room available, add at front.')
        steps.append((key, {'op': f'put({k},{v})', 'evicted': ev}, None, note))
    else:
        r = lc.get(k)
        steps.append(('moveToFront(n)' if r != -1 else 'return -1', {'op': f'get({k})', 'result': r}, f'get({k}) = {r}', f'get({k}): ' + ('hit, move to front (now most recent).' if r != -1 else 'miss, return -1.')))
    steps[-1][1]['order (recent first)'] = list(reversed(lc.d.keys()))
# attach lists
fr = TR('Capacity 2 trace', lru_code, steps)
for f, st in zip(fr['frames'], steps): f['lists'] = [{'name': 'Recency (front=newest)', 'items': st[1]['order (recent first)'], 'kind': 'list'}]; f['vars'].pop('order (recent first)')
PT('lru-cache', '🗃️', 'LRU Cache', 'Fixed-size cache that evicts the Least Recently Used entry, with O(1) get and put.',
 [('Requirements', 'get(key) and put(key, value) in O(1); when full, evict the entry unused for the longest time.'),
  ('Data structures', 'HashMap for O(1) lookup plus a doubly linked list ordering entries by recency. Map values point at list nodes, so removal and move-to-front are O(1).'),
  ('OOP design', 'Generic Cache<K,V> interface; LRUCache implements it; EvictionPolicy as a Strategy (LRU, LFU, FIFO) for flexibility; make it thread-safe with a lock if shared.'),
  ('Shortcut', 'In Java, extend LinkedHashMap with accessOrder=true and override removeEldestEntry.')],
 [('I', 330, 40, '<<interface>> Cache<K,V>', ['+ get(k)', '+ put(k,v)'], 220), ('L', 330, 170, 'LRUCache<K,V>', ['- cap', '- map: HashMap', '- list: DLL'], 210), ('N', 120, 300, 'Node', ['key, val', 'prev, next'], 140), ('Ep', 540, 300, '<<interface>> EvictionPolicy', ['+ victim()'], 210)],
 [('L', 'I', '', True), ('L', 'N', '*', False), ('L', 'Ep', 'uses', False)],
 [('LRUCache implements Cache.', 'L:active I:active', 'L-I:active'), ('Nodes form the recency list; map indexes them.', 'N:found'), ('Eviction can be a pluggable policy.', 'Ep:found')],
 fr,
 'class LRU<K,V> extends LinkedHashMap<K,V> {\n    private final int cap;\n    LRU(int cap) { super(16, 0.75f, true); this.cap = cap; }   // true = access order\n    protected boolean removeEldestEntry(Map.Entry<K,V> e) { return size() > cap; }\n}',
 py='from collections import OrderedDict\nclass LRU:\n    def __init__(s, cap): s.cap, s.d = cap, OrderedDict()\n    def get(s, k):\n        if k not in s.d: return -1\n        s.d.move_to_end(k); return s.d[k]\n    def put(s, k, v):\n        s.d[k] = v; s.d.move_to_end(k)\n        if len(s.d) > s.cap: s.d.popitem(last=False)')

# --- Rate limiter (token bucket, real)
class Bucket:
    def __init__(s, cap, rate): s.cap, s.rate, s.tok, s.t = cap, rate, cap, 0.0
    def allow(s, now):
        s.tok = min(s.cap, s.tok + (now - s.t) * s.rate); s.t = now
        if s.tok >= 1: s.tok -= 1; return True
        return False
rl_code = '''class TokenBucket implements RateLimiter {
    double tokens, cap, ratePerSec; long last;
    synchronized boolean allow(long now) {
        tokens = Math.min(cap, tokens + (now - last) / 1000.0 * ratePerSec);   // refill
        last = now;
        if (tokens >= 1) { tokens -= 1; return true; }
        return false;
    }
}'''
bk = Bucket(3, 1); steps = []
for now in (0, 0, 0, 0, 1.0, 1.5, 3.0):
    ok = bk.allow(now)
    steps.append(('tokens = Math.min', {'time(s)': now, 'tokens': round(bk.tok + (1 if ok else 0), 2)}, None, f'At t={now}s refill: tokens before request = {round(bk.tok + (1 if ok else 0), 2)}.'))
    steps.append(('if (tokens >= 1)', {'time(s)': now, 'tokens left': round(bk.tok, 2)}, 'ALLOW' if ok else 'REJECT (429)', ('Allowed, one token used.' if ok else 'Less than 1 token: request rejected.')))
PT('rate-limiter', '🚦', 'Rate Limiter', 'Limit how many requests a client can make per time window.',
 [('Requirements', 'allow(clientId) returns true or false; configurable limits per client; thread-safe; low overhead.'),
  ('Algorithms', 'Fixed window counter (simple, bursts at the edges), sliding window log (accurate, memory heavy), sliding window counter (compromise), token bucket (allows bursts up to capacity, steady refill rate), leaky bucket (smooth output).'),
  ('OOP design', 'RateLimiter interface; TokenBucket, FixedWindow implement it (Strategy); a factory or registry keeps one limiter per client in a ConcurrentHashMap.'),
  ('Demo', 'Token bucket: capacity 3, refill 1 token/s. Three quick requests pass, the fourth is rejected, then tokens return over time.')],
 [('R', 330, 40, '<<interface>> RateLimiter', ['+ allow(clientId): bool'], 230), ('T', 140, 190, 'TokenBucket', ['- tokens, cap, rate', '- last'], 190), ('F', 520, 190, 'FixedWindow', ['- count, windowStart'], 190), ('Rg', 330, 320, 'LimiterRegistry', ['Map<clientId, RateLimiter>'], 230)],
 [('T', 'R', '', True), ('F', 'R', '', True), ('Rg', 'R', '*', False)],
 [('One interface, many algorithms.', 'R:active T:found F:found'), ('Registry keeps a limiter per client.', 'Rg:current', 'Rg-R:active')],
 TR('Token bucket (cap 3, 1 token/s)', rl_code, steps),
 'interface RateLimiter { boolean allow(String clientId); }\nclass LimiterRegistry {\n    Map<String, RateLimiter> m = new ConcurrentHashMap<>();\n    boolean allow(String id) { return m.computeIfAbsent(id, k -> new TokenBucket(3, 1)).allow(id); }\n}',
 py='import time\nclass TokenBucket:\n    def __init__(s, cap, rate): s.cap, s.rate, s.tok, s.t = cap, rate, cap, time.time()\n    def allow(s):\n        now = time.time()\n        s.tok = min(s.cap, s.tok + (now - s.t) * s.rate); s.t = now\n        if s.tok >= 1: s.tok -= 1; return True\n        return False')

# --- Notification system (real)
class Notifier:
    def __init__(s): s.channels = {}; s.prefs = {}; s.sent = []
    def reg(s, n, ch): s.channels[n] = ch
    def notify(s, user, msg):
        out = []
        for ch in s.prefs.get(user, []): out.append(s.channels[ch](user, msg))
        return out
nf = Notifier(); nf.reg('email', lambda u, m: f'EMAIL to {u}: {m}'); nf.reg('sms', lambda u, m: f'SMS to {u}: {m}'); nf.reg('push', lambda u, m: f'PUSH to {u}: {m}')
nf.prefs = {'Ann': ['email', 'push'], 'Bob': ['sms']}
nt_code = '''interface Channel { void send(String user, String msg); }
class NotificationService {
    Map<String, List<Channel>> prefs = new HashMap<>();
    void notify(String user, String msg) {
        for (Channel c : prefs.getOrDefault(user, List.of()))
            c.send(user, msg);
    }
}'''
steps = []
for u in ('Ann', 'Bob', 'Cy'):
    steps.append(('void notify(String user', {'user': u, 'channels': nf.prefs.get(u, [])}, None, f'notify({u}): look up channel preferences.'))
    for o in nf.notify(u, 'order shipped'): steps.append(('c.send(user, msg)', {'user': u}, o, 'Each preferred channel sends via the common interface.'))
    if u not in nf.prefs: steps.append(('for (Channel c', {'user': u, 'channels': []}, None, 'No preferences: nothing is sent (an empty list, no null check).'))
PT('notification-system', '🔔', 'Notification System', 'Send email, SMS and push notifications by user preference, easy to extend with new channels.',
 [('Requirements', 'Multiple channels, per-user preferences, templates, retries, async sending, easy to add channels.'),
  ('Classes', 'NotificationService, Channel interface (Email, SMS, Push), User preferences, Notification (message + type), TemplateEngine, RetryPolicy.'),
  ('Patterns', 'Strategy for channels, Factory to create a channel by name, Observer for event triggers (OrderShipped -> notify), Decorator for retry/logging, Chain of Responsibility for fallbacks.'),
  ('Scale notes', 'Put a queue between the service and senders so slow providers do not block the app. Make sends idempotent.')],
 [('N', 330, 40, 'NotificationService', ['+ notify(user, msg)'], 230), ('C', 330, 170, '<<interface>> Channel', ['+ send(user, msg)'], 220), ('E', 120, 300, 'EmailChannel', None, 150), ('S', 330, 300, 'SmsChannel', None, 130), ('P', 540, 300, 'PushChannel', None, 140), ('Pf', 120, 120, 'Preferences', ['user -> channels'], 160)],
 [('N', 'C', 'uses', False), ('E', 'C', '', True), ('S', 'C', '', True), ('P', 'C', '', True), ('N', 'Pf', 'reads', False)],
 [('Service reads user preferences.', 'N:active Pf:found', 'N-Pf:active'), ('Sends through the Channel interface.', 'C:active', 'N-C:active'), ('New channel = new class only (OCP).', 'E:new S:new P:new')],
 TR('Fan out by preference', nt_code, steps),
 'class NotificationService {\n    Map<String, List<Channel>> prefs;\n    ExecutorService pool = Executors.newFixedThreadPool(4);\n    void notify(String user, String msg) {\n        for (Channel c : prefs.getOrDefault(user, List.of()))\n            pool.submit(() -> c.send(user, msg));   // async, do not block caller\n    }\n}')

# --- BookMyShow (seat locking, real)
class Show:
    def __init__(s): s.seats = {f'S{i}': 'FREE' for i in range(1, 5)}; s.owner = {}
    def lock(s, user, seat):
        if s.seats[seat] != 'FREE': return False
        s.seats[seat] = 'LOCKED'; s.owner[seat] = user; return True
    def pay(s, user, seat):
        if s.owner.get(seat) == user and s.seats[seat] == 'LOCKED': s.seats[seat] = 'BOOKED'; return True
        return False
    def expire(s, seat): s.seats[seat] = 'FREE'; s.owner.pop(seat, None)
sh = Show(); bk_steps = []
def tbl(note):
    st = {'FREE': None, 'LOCKED': 'active', 'BOOKED': 'found'}
    rows = [[k, v, sh.owner.get(k, '-')] for k, v in sh.seats.items()]
    bk_steps.append((note, [('Show 7pm seats', ['Seat', 'Status', 'Held by'], rows, {i: st[r[1]] for i, r in enumerate(rows) if st[r[1]]})]))
tbl('All seats FREE.')
r = sh.lock('Ann', 'S2'); tbl(f'Ann locks S2 (success={r}). Others cannot pick it while she pays.')
r = sh.lock('Bob', 'S2'); tbl(f'Bob tries S2 at the same time: lock fails (success={r}). No double booking.')
r = sh.pay('Ann', 'S2'); tbl(f'Ann pays: S2 becomes BOOKED (success={r}).')
r = sh.lock('Bob', 'S3'); tbl('Bob locks S3 instead.')
sh.expire('S3'); tbl('Bob does not pay in time: lock expires, S3 is FREE again.')
PT('bookmyshow', '🎟️', 'BookMyShow (Ticket Booking)', 'Design a movie ticket system that never double-books a seat.',
 [('Requirements', 'Cities, theatres, screens, shows, seats with types and prices; search by movie and city; select seats, pay, get a booking; handle concurrent users.'),
  ('Classes', 'Movie, Theatre, Screen, Show, Seat, ShowSeat (seat state per show), Booking, Payment, User, BookingService, SeatLockProvider.'),
  ('Concurrency', 'Seat status FREE -> LOCKED (with timeout) -> BOOKED. Locking must be atomic (synchronized, DB row lock, or compare-and-set) so two users cannot lock the same ShowSeat. Expire locks to release abandoned seats.'),
  ('Patterns', 'Strategy for pricing, Factory for payment methods, Observer for notifications, Singleton/DI for the BookingService.')],
 [('Th', 100, 50, 'Theatre', ['- city', '- screens'], 150), ('Sc', 300, 50, 'Screen', None, 110), ('Sw', 500, 50, 'Show', ['- movie, time', '- showSeats'], 160), ('SS', 500, 190, 'ShowSeat', ['- status', '- lockedBy'], 160), ('Bs', 230, 190, 'BookingService', ['+ lock(seats)', '+ confirm(pay)'], 190), ('Bk', 230, 320, 'Booking', ['- user, seats', '- payment'], 170), ('Pm', 520, 320, 'Payment', None, 110)],
 [('Th', 'Sc', '*', False), ('Sc', 'Sw', '*', False), ('Sw', 'SS', '*', False), ('Bs', 'SS', 'locks', True), ('Bs', 'Bk', 'creates', True), ('Bk', 'Pm', '1', False)],
 [('Hierarchy: Theatre, Screen, Show.', 'Th:active Sc:active Sw:active'), ('Seat state lives per show (ShowSeat).', 'SS:found', 'Sw-SS:active'), ('BookingService locks, then confirms.', 'Bs:current', 'Bs-SS:active'), ('A Booking is created after payment.', 'Bk:new Pm:new', 'Bs-Bk:active')],
 TB('Seat locking scenario', bk_steps),
 'class ShowSeat {\n    enum Status { FREE, LOCKED, BOOKED }\n    private Status status = Status.FREE; private String lockedBy;\n    synchronized boolean tryLock(String user) {          // atomic check-and-set\n        if (status != Status.FREE) return false;\n        status = Status.LOCKED; lockedBy = user; return true;\n    }\n    synchronized boolean confirm(String user) {\n        if (status == Status.LOCKED && user.equals(lockedBy)) { status = Status.BOOKED; return true; }\n        return false;\n    }\n    synchronized void expire() { if (status == Status.LOCKED) { status = Status.FREE; lockedBy = null; } }\n}')

save('70-more-patterns.json', P70)
save('80-more-practice.json', P80)
