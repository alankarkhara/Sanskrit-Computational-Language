/- SCL F0 proof sketch as Lean 4 source. NOT machine-checked in this distribution.
   No external axioms or sorry declarations. Requires independent Lean build. -/
namespace SCLF0
inductive Ty where | nat | bool deriving DecidableEq, Repr
inductive Expr : Ty → Type where
  | num : Nat → Expr .nat
  | boolean : Bool → Expr .bool
  | add : Expr .nat → Expr .nat → Expr .nat
  | mul : Expr .nat → Expr .nat → Expr .nat
  | eqNat : Expr .nat → Expr .nat → Expr .bool
  | band : Expr .bool → Expr .bool → Expr .bool

def Value : Ty → Type
  | .nat => Nat
  | .bool => Bool

def eval : {t : Ty} → Expr t → Value t
  | _, .num n => n
  | _, .boolean b => b
  | _, .add x y => eval x + eval y
  | _, .mul x y => eval x * eval y
  | _, .eqNat x y => decide (eval x = eval y)
  | _, .band x y => eval x && eval y

/- Total evaluation supplies progress for the intrinsically typed fragment. -/
theorem progress {t : Ty} (e : Expr t) : ∃ v : Value t, eval e = v :=
  ⟨eval e, rfl⟩

/- The result inhabits Value t by construction: preservation, without an
   untyped small-step relation. This does not prove the Python parser sound. -/
theorem preservation {t : Ty} (e : Expr t) : ∃ v : Value t, eval e = v :=
  ⟨eval e, rfl⟩

theorem add_zero (e : Expr .nat) : eval (.add e (.num 0)) = eval e := by
  simp [eval]

theorem mul_one (e : Expr .nat) : eval (.mul e (.num 1)) = eval e := by
  simp [eval]
end SCLF0
