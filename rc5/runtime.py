"""Public RC5 research facade. Review and authorization are distinct entry points.
This module does not turn review readiness or a sender signature into authority.
"""
from rc5.integrated import evaluate, resume, confirm, amend, replay_amendments, handoff, receive
from rc5.e427_authority import execute as execute_authorized_math, verify as verify_authorized_math, Ledger as ComputationLedger
from rc5.e434_integrated import Integrated as TransactionalAgentLedger

__all__=['evaluate','resume','confirm','amend','replay_amendments','handoff','receive','execute_authorized_math','verify_authorized_math','ComputationLedger','TransactionalAgentLedger']

# E4.45 explicit controlled English execution routes.
from rc5.e445_gateway import prepare as prepare_instruction, execute as execute_instruction, verify as verify_instruction
__all__ += ["prepare_instruction", "execute_instruction", "verify_instruction"]

# E4.46 unrestricted prose acceptance and advisory hybrid fallback.
from rc5.e446_hybrid import analyze as analyze_prose, interpret as interpret_prose, handoff as handoff_prose, receive as receive_prose, execute as execute_prose
__all__ += ['analyze_prose','interpret_prose','handoff_prose','receive_prose','execute_prose']

from rc5.e446_hybrid import resume as resume_prose, confirm as confirm_prose
__all__ += ["resume_prose", "confirm_prose"]

# Optional application controller: native confirmation is authoritative for
# meaning only; ordinary and mixed prose remain explicitly advisory.
from rc5.guarded_prose import interpret_guarded_prose
__all__ += ["interpret_guarded_prose"]
