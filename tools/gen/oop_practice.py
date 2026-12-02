import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from oop_lib import *
S = 'Practice Designs'
T_ = []

def lld(id, emoji, title, summ, concepts, nodes, edges, steps, java, extra=None, vb=(700, 380), w=160, py=None):
    return T(id, S, emoji, title, summ, concepts, [D(title + ' class diagram', nodes, edges, steps, vb=vb, w=w)] + (extra or []),
             [E(title + ' skeleton', java=java, py=py)], ['Start from requirements, find nouns (classes) and verbs (methods).', 'Prefer interfaces + composition; apply the pattern named here.', 'Sketch UML before code.'])

T_.append(lld('parking-lot', '🅿️', 'Parking Lot', 'Design a multi-floor lot that issues tickets, finds spots and takes payment.',
 [('Requirements', 'Multiple floors, spots of types (compact, large, bike), entry/exit gates, ticket on entry, fee by time, payment on exit.'),
  ('Classes', 'ParkingLot (Singleton), Floor, Spot (abstract) with subtypes, Vehicle (abstract) with subtypes, Ticket, FeeStrategy, Payment.'),
  ('Patterns', 'Singleton for the lot, Strategy for fee calculation (hourly, flat), Factory for spots/vehicles.'),
  ('Flow', 'Vehicle arrives -> lot finds a free spot matching its type -> Ticket created -> on exit compute fee via strategy -> free the spot.')],
 [('L', 320, 40, 'ParkingLot', ['- floors', '+ park(v): Ticket', '+ exit(t): fee'], 210), ('F', 100, 170, 'Floor', ['- spots', '+ findSpot(type)'], 180), ('Sp', 100, 300, 'Spot', ['- id, type', '- free'], 160), ('V', 320, 300, 'Vehicle', ['- plate, type'], 150), ('T', 540, 170, 'Ticket', ['- spot, entry time'], 170), ('Fs', 540, 300, '<<interface>> FeeStrategy', ['+ fee(minutes)'], 190)],
 [('L', 'F', '1..*', False), ('F', 'Sp', '1..*', False), ('L', 'T', 'issues', False), ('T', 'Sp', '', False), ('T', 'V', '', False), ('L', 'Fs', 'uses', True)],
 [('Core aggregate: ParkingLot owns Floors.', 'L:active F:active', 'L-F:active'), ('Each Floor owns Spots.', 'Sp:new', 'F-Sp:active'), ('Vehicles park in compatible Spots.', 'V:new', ''), ('A Ticket links Vehicle, Spot and entry time.', 'T:new', 'L-T:active T-Sp:active T-V:active'), ('FeeStrategy computes the price on exit.', 'Fs:new', 'L-Fs:active')],
 'enum VehicleType { BIKE, CAR, TRUCK }\nabstract class Vehicle { String plate; VehicleType type; }\nclass Spot { int id; VehicleType type; boolean free = true; }\nclass Floor {\n    List<Spot> spots;\n    Optional<Spot> findSpot(VehicleType t) {\n        return spots.stream().filter(s -> s.free && s.type == t).findFirst();\n    }\n}\ninterface FeeStrategy { double fee(long minutes); }\nclass HourlyFee implements FeeStrategy { public double fee(long m) { return Math.ceil(m / 60.0) * 2; } }\nclass Ticket { Spot spot; Vehicle v; long entry = System.currentTimeMillis(); }\nclass ParkingLot {\n    private static final ParkingLot I = new ParkingLot();\n    List<Floor> floors; FeeStrategy fee = new HourlyFee();\n    Ticket park(Vehicle v) { /* find spot, mark taken, return ticket */ return null; }\n    double exit(Ticket t) { t.spot.free = true; return fee.fee(30); }\n}'))

T_.append(lld('library-management', '📚', 'Library Management', 'Design books, members, lending and fines.',
 [('Requirements', 'Catalogue of books with many copies, members, search by title/author, borrow and return, due dates and fines, reservations.'),
  ('Classes', 'Library, Book (title, author), BookItem (a physical copy with barcode and status), Member, Loan, Fine, Catalog.'),
  ('Key idea', 'Separate Book (abstract title) from BookItem (physical copy). A Member has many Loans; a Loan links one Member and one BookItem.'),
  ('Patterns', 'Observer for reservation notifications, Strategy for fines, Factory for member types.')],
 [('Li', 320, 40, 'Library', ['+ search(q)', '+ checkout(m, item)'], 200), ('B', 100, 170, 'Book', ['- title, author'], 150), ('Bi', 100, 300, 'BookItem', ['- barcode', '- status'], 160), ('M', 540, 170, 'Member', ['- name', '- loans'], 150), ('Lo', 540, 300, 'Loan', ['- due date', '+ returnItem()'], 180), ('Fi', 320, 300, 'Fine', ['- amount'], 120)],
 [('Li', 'B', 'catalog', False), ('B', 'Bi', '1..*', False), ('Li', 'M', 'members', False), ('M', 'Lo', '0..*', False), ('Lo', 'Bi', '', False), ('Lo', 'Fi', 'may incur', True)],
 [('Library manages Books and Members.', 'Li:active B:active M:active', 'Li-B:active Li-M:active'), ('A Book has many physical copies: BookItem.', 'Bi:new', 'B-Bi:active'), ('Borrowing creates a Loan between a Member and a BookItem.', 'Lo:new', 'M-Lo:active Lo-Bi:active'), ('Late return creates a Fine.', 'Fi:new', 'Lo-Fi:active')],
 'enum Status { AVAILABLE, LOANED, RESERVED }\nclass Book { String title, author; List<BookItem> copies; }\nclass BookItem { String barcode; Status status = Status.AVAILABLE; Book book; }\nclass Member { String name; List<Loan> loans = new ArrayList<>(); }\nclass Loan {\n    Member m; BookItem item; LocalDate due;\n    Loan(Member m, BookItem i) { this.m = m; item = i; due = LocalDate.now().plusDays(14); i.status = Status.LOANED; }\n    long returnItem() { item.status = Status.AVAILABLE; return Math.max(0, ChronoUnit.DAYS.between(due, LocalDate.now())) * 1; }\n}'))

T_.append(lld('elevator', '🛗', 'Elevator System', 'Design elevators that serve requests efficiently using a state machine and scheduling.',
 [('Requirements', 'Several elevators and floors, hall calls (up/down) and cabin calls (floor), doors, capacity, a scheduler that picks which elevator answers a call.'),
  ('Classes', 'ElevatorSystem, Elevator, Request, Direction (enum), State (Idle, MovingUp, MovingDown, DoorsOpen), Scheduler interface.'),
  ('Patterns', 'State for the elevator behaviour, Strategy for scheduling (nearest car, SCAN), Command for requests, Observer for display panels.'),
  ('Algorithm', 'SCAN: keep going in the current direction serving requests on the way, then reverse. Keep a sorted set of up-stops and down-stops.')],
 [('S', 320, 40, 'ElevatorSystem', ['+ request(floor, dir)'], 210), ('E', 120, 170, 'Elevator', ['- floor', '- direction', '- stops', '+ step()'], 170), ('Sc', 520, 170, '<<interface>> Scheduler', ['+ pick(elevators, req)'], 210), ('St', 120, 320, '<<interface>> ElevatorState', None, 190), ('R', 520, 320, 'Request', ['- floor, direction'], 170)],
 [('S', 'E', '1..*', False), ('S', 'Sc', 'uses', True), ('E', 'St', 'state', False), ('S', 'R', 'receives', True)],
 [('ElevatorSystem coordinates all cars.', 'S:active E:active', 'S-E:active'), ('A Request arrives from a floor button.', 'R:new', 'S-R:active'), ('Scheduler picks the best Elevator (Strategy).', 'Sc:new', 'S-Sc:active'), ('Elevator changes behaviour through its State (idle, moving, doors open).', 'St:new', 'E-St:active')],
 'enum Direction { UP, DOWN, IDLE }\nclass Request { int floor; Direction dir; }\ninterface Scheduler { Elevator pick(List<Elevator> es, Request r); }\nclass NearestScheduler implements Scheduler {\n    public Elevator pick(List<Elevator> es, Request r) {\n        return Collections.min(es, Comparator.comparingInt(e -> Math.abs(e.floor - r.floor)));\n    }\n}\nclass Elevator {\n    int floor; Direction dir = Direction.IDLE;\n    TreeSet<Integer> stops = new TreeSet<>();\n    void addStop(int f) { stops.add(f); }\n    void step() { /* move one floor toward next stop, open doors on arrival */ }\n}'))

ttt = ['class Board {', '    char[][] g = new char[3][3];', '    boolean place(int r, int c, char m) {', '        if (g[r][c] != 0) return false;', '        g[r][c] = m; return true;', '    }', '}', 'Board b = new Board();', 'b.place(1, 1, \'X\');', 'b.place(1, 1, \'O\');', 'b.place(0, 0, \'O\');']
T_.append(lld('tic-tac-toe', '❌', 'Tic-Tac-Toe', 'Design a game with Board, Players and win detection.',
 [('Requirements', '3x3 board, two players alternate, detect win (row/col/diagonal) or draw. Make it extendable to NxN and AI players.'),
  ('Classes', 'Game (controller), Board (grid, place, isFull, hasWinner), Player (interface or abstract, HumanPlayer, BotPlayer), Mark (enum), Move.'),
  ('Design choices', 'Board knows nothing about players, only marks. Game owns the turn loop. Player strategy decides the move (Strategy pattern).'),
  ('Win check', 'After each move check only the row, column and diagonals touched. For NxN keep counters per row/col: O(1) per move.')],
 [('G', 320, 40, 'Game', ['- current', '+ play()'], 180), ('B', 120, 190, 'Board', ['- grid', '+ place(r,c,m)', '+ hasWinner()'], 180), ('P', 520, 190, '<<abstract>> Player', ['- mark', '+ nextMove(board)'], 200), ('H', 420, 330, 'HumanPlayer', None, 140), ('Bo', 620, 330, 'BotPlayer', None, 120)],
 [('G', 'B', 'has-a', False), ('G', 'P', '2', False), ('H', 'P', '', True), ('Bo', 'P', '', True)],
 [('Game owns a Board and two Players.', 'G:active B:active P:active', 'G-B:active G-P:active'), ('Board stores marks and checks win.', 'B:found'), ('Player decides moves; Human and Bot differ (Strategy).', 'H:new Bo:new', 'H-P:active Bo-P:active'), ('Game loop: ask current player for a move, apply to board, check win, swap.', 'G:swap')],
 'enum Mark { X, O }\nclass Board {\n    private final Mark[][] g = new Mark[3][3];\n    boolean place(int r, int c, Mark m) {\n        if (g[r][c] != null) return false;\n        g[r][c] = m; return true;\n    }\n    boolean hasWinner(Mark m) { /* check rows, cols, diagonals */ return false; }\n}\nabstract class Player {\n    final Mark mark; Player(Mark m) { mark = m; }\n    abstract int[] nextMove(Board b);\n}\nclass Game {\n    Board board = new Board(); Player[] ps; int turn;\n    void play() {\n        while (true) {\n            Player p = ps[turn % 2];\n            int[] mv = p.nextMove(board);\n            if (board.place(mv[0], mv[1], p.mark)) {\n                if (board.hasWinner(p.mark)) break;\n                turn++;\n            }\n        }\n    }\n}',
 extra=[C('Board.place trace', ttt, [
   ('Board b = new Board();', {'cells used': 0}, None, 'Empty 3x3 board.'),
   ('b.place(1, 1, \'X\');', {'r': 1, 'c': 1, 'm': 'X'}, None, 'X plays centre.'),
   ('if (g[r][c] != 0)', {'g[1][1]': 0}, None, 'Cell is empty.'),
   ('g[r][c] = m;', {'g[1][1]': 'X'}, 'placed X', 'Mark stored, returns true.'),
   ('b.place(1, 1, \'O\');', {'m': 'O'}, None, 'O tries the same cell.'),
   ('if (g[r][c] != 0)', {'g[1][1]': 'X'}, 'rejected (false)', 'Cell taken: returns false and the turn is not consumed.'),
   ('b.place(0, 0, \'O\');', {'m': 'O'}, 'placed O', 'A valid move succeeds.')])]))

atm = ['class Atm {', '    State state = State.IDLE;', '    int balance = 100;', '    void insertCard() { if (state == State.IDLE) state = State.CARD_IN; }', '    void enterPin(int p) { if (state == State.CARD_IN && p == 1234) state = State.AUTH; }', '    void withdraw(int a) {', '        if (state == State.AUTH && a <= balance) balance -= a;', '    }', '}']
T_.append(lld('atm', '🏧', 'ATM', 'Design an ATM with card, PIN, accounts and cash dispensing using a state machine.',
 [('Requirements', 'Insert card, enter PIN, check balance, withdraw, deposit, eject card. Handle wrong PIN, insufficient funds, and cash availability.'),
  ('Classes', 'ATM, Card, Account (Savings, Current), Bank (service), CashDispenser, Transaction (Withdraw, Deposit), ATMState.'),
  ('Patterns', 'State for the ATM flow (Idle, HasCard, Authenticated), Chain of Responsibility for dispensing notes (100, 50, 20), Command for transactions.'),
  ('Rules', 'Only the Account changes balances (encapsulation). The ATM talks to the Bank through an interface (DIP), so the bank can be faked in tests.')],
 [('A', 320, 40, 'ATM', ['- state', '+ insertCard()', '+ enterPin()', '+ withdraw()'], 200), ('S', 100, 190, '<<interface>> ATMState', None, 190), ('Bk', 540, 190, '<<interface>> BankService', ['+ verify(card, pin)', '+ debit(acct, amt)'], 220), ('C', 100, 330, 'Card', ['- number'], 130), ('Ac', 540, 330, 'Account', ['- balance'], 150), ('D', 320, 330, 'CashDispenser', ['+ dispense(amt)'], 170)],
 [('A', 'S', 'state', False), ('A', 'Bk', 'uses', True), ('A', 'D', 'has-a', False), ('A', 'C', 'reads', True), ('Bk', 'Ac', '', False)],
 [('ATM is the controller.', 'A:active'), ('It delegates behaviour to its current State.', 'S:new', 'A-S:active'), ('It reaches accounts only through BankService.', 'Bk:new Ac:new', 'A-Bk:active Bk-Ac:active'), ('CashDispenser hands out notes.', 'D:new', 'A-D:active'), ('Card identifies the customer.', 'C:new', 'A-C:active')],
 'enum State { IDLE, CARD_IN, AUTH }\ninterface BankService {\n    boolean verify(String card, int pin);\n    boolean debit(String acct, int amt);\n}\nclass CashDispenser {\n    int[] notes = {100, 50, 20};\n    void dispense(int amt) { for (int n : notes) { int k = amt / n; amt %= n; /* release k notes */ } }\n}\nclass Atm {\n    State state = State.IDLE; BankService bank; CashDispenser disp;\n    void insertCard(String c) { if (state == State.IDLE) state = State.CARD_IN; }\n    void enterPin(int p) { if (state == State.CARD_IN && bank.verify("card", p)) state = State.AUTH; }\n    void withdraw(int a) { if (state == State.AUTH && bank.debit("acct", a)) disp.dispense(a); }\n}',
 extra=[C('ATM state flow', atm, [
   ('state = State.IDLE', {'state': 'IDLE', 'balance': 100}, None, 'Machine waits for a card.'),
   ('void withdraw', {'state': 'IDLE'}, 'ignored: not authenticated', 'withdraw() before login does nothing: the state guards it.'),
   ('void insertCard()', {'state': 'CARD_IN'}, None, 'Card inserted: IDLE -> CARD_IN.'),
   ('void enterPin(int p)', {'state': 'AUTH', 'p': 1234}, None, 'Correct PIN: CARD_IN -> AUTH.'),
   ('if (state == State.AUTH && a <= balance)', {'a': 30, 'balance': 100}, None, 'withdraw(30): authenticated and enough balance.'),
   ('balance -= a;', {'balance': 70}, 'dispensed 30', 'Balance reduced; cash dispensed.')])]))

# interview Q&A
def qa(i, title, qs):
    return T('interview-qa-%d' % i, 'OOP Interview Questions', '🎤', title, 'Short, crisp answers to commonly asked OOP questions.',
      [(q, a) for q, a in qs],
      [TB(title + ' (quick table)', [('Question vs one-line answer.', [('Q&A', ['Question', 'Short answer'], [[q[:60], a[:70]] for q, a in qs], {})]), ('Say the short answer first, then add one example.', [('Q&A', ['Question', 'Short answer'], [[q[:60], a[:70]] for q, a in qs], {0: 'found'})])])],
      [E('How to answer', explain='Answer in three parts: definition, why it matters, a tiny example. Example for question 1: "' + qs[0][0] + '" -> ' + qs[0][1])],
      ['Lead with a definition.', 'Give one concrete example.', 'Mention trade-offs.'])

T_.append(qa(1, 'Interview Q&A 1: Fundamentals', [
 ('1. What are the four pillars of OOP?', 'Encapsulation (hide data), Abstraction (hide complexity), Inheritance (reuse via is-a), Polymorphism (many forms behind one interface).'),
 ('2. Class vs object?', 'A class is a blueprint; an object is an instance with its own state in memory.'),
 ('3. Abstract class vs interface?', 'Abstract class: shared state and partial code, single inheritance. Interface: contract, many allowed, no instance state.'),
 ('4. Overloading vs overriding?', 'Overloading: same name, different parameters, resolved at compile time. Overriding: subclass replaces a method, resolved at run time.'),
 ('5. What is a constructor? Can it be inherited or virtual?', 'It initialises an object. Constructors are not inherited, not overridable; a child calls the parent one via super(...).')]))
T_.append(qa(2, 'Interview Q&A 2: Language Details', [
 ('6. Is Java pass-by-value or pass-by-reference?', 'Always pass-by-value; for objects the value is a copy of the reference.'),
 ('7. == vs equals()?', '== compares references/primitives; equals compares logical content when overridden.'),
 ('8. Why override hashCode with equals?', 'Hash collections use hashCode first; equal objects must have equal hashes or lookups fail.'),
 ('9. Shallow vs deep copy?', 'Shallow shares inner objects; deep duplicates the whole graph.'),
 ('10. What does static mean?', 'Belongs to the class, one shared copy, no this; used for constants and utilities.')]))
T_.append(qa(3, 'Interview Q&A 3: Design Thinking', [
 ('11. Composition vs inheritance?', 'Composition (has-a) is more flexible and less coupled; inherit only for true is-a.'),
 ('12. What is coupling and cohesion?', 'Coupling: dependence between classes (want low). Cohesion: how related a class\'s members are (want high).'),
 ('13. What is SOLID?', 'SRP, Open/Closed, Liskov, Interface Segregation, Dependency Inversion: five rules for maintainable design.'),
 ('14. What is dependency injection?', 'Supply a class\'s dependencies from outside (constructor) instead of creating them inside.'),
 ('15. What is the Law of Demeter?', 'Talk only to direct collaborators; avoid a.getB().getC().do().')]))
T_.append(qa(4, 'Interview Q&A 4: Patterns and Runtime', [
 ('16. Name 3 patterns you used and why.', 'Strategy (swap algorithms), Observer (event notification), Factory (decouple creation).'),
 ('17. How to make a thread-safe Singleton?', 'Enum singleton, holder idiom, or double-checked locking with volatile.'),
 ('18. Strategy vs State?', 'Both delegate to an interface. Strategy: client picks algorithm. State: object switches its own state; behaviour follows state.'),
 ('19. Decorator vs Proxy?', 'Decorator adds responsibilities; Proxy controls access to the same subject.'),
 ('20. What is the diamond problem?', 'Ambiguity from inheriting one member via two paths; C++ uses virtual inheritance, Java forbids multiple class inheritance and makes you resolve default methods.')]))

save('60-practice.json', T_)
