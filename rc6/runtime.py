"""RC6 additive facade: all RC5 entry points retain identical objects/contracts.

The new document coordinator combines bounded review routes, never substitutes
an incomplete local analysis for a whole-source review, and never executes.
"""
from rc5 import runtime as _rc5
from rc5.runtime import *  # same public callables, not wrapped or reinterpreted
from rc6.alankar44 import analyze_document, compile_document, verify_document
from rc6.alankar44 import compile_legacy_document, verify_legacy_document
__all__ = list(_rc5.__all__) + ['analyze_document','compile_document',
    'verify_document','compile_legacy_document','verify_legacy_document']

# Canonical RC6 taxonomy/provenance query APIs; independent of execution.
from rc6.taxonomy import list_alankar_rules, resolve_alankar_rule, taxonomy_summary
__all__ += ['list_alankar_rules','resolve_alankar_rule','taxonomy_summary']

# CERT46 construction review is an explicit, non-authorizing bounded profile.
from rc6.alankar46 import (analyze_constructions, compile_constructions,
                           verify_constructions, construction_inventory)
__all__ += ['analyze_constructions','compile_constructions',
            'verify_constructions','construction_inventory']

# CERT47 bilingual/embedded profile. The CERT46 interfaces remain unchanged.
from rc6.alankar47 import (analyze_constructions_v2, compile_constructions_v2,
                          verify_constructions_v2, construction_inventory_v2,
                          compare_constructions)
__all__ += ['analyze_constructions_v2','compile_constructions_v2',
            'verify_constructions_v2','construction_inventory_v2','compare_constructions']

# CERT48: compose existing clause grammars and opt in to extended document review.
from rc6.alankar48 import (analyze_composed, compile_composed, verify_composed,
                            compile_document_v2, verify_document_v2)
__all__ += ['analyze_composed','compile_composed','verify_composed',
            'compile_document_v2','verify_document_v2']

# CERT71: opt-in source-bound native alternative review; no action authorization.
from rc6.source_variants import analyze_source_variants, verify_source_variants
__all__ += ['analyze_source_variants','verify_source_variants']

# CERT72: source-separated dental sandhi profiles, implementing AL-71-SOURCE-VARIANT.
from rc6.sandhi_profiles import analyze_sandhi_profiles, verify_sandhi_profiles
__all__ += ['analyze_sandhi_profiles','verify_sandhi_profiles']

# CERT86: exact-source historical hypothesis review, never an execution route.
from rc6.historical_review import (analyze_historical_token, verify_historical_token,
                                   analyze_historical_document, verify_historical_document)
__all__ += ['analyze_historical_token','verify_historical_token',
            'analyze_historical_document','verify_historical_document']

# CERT94: additive unrestricted English gateway; no inherited callables changed.
from rc6.unified_prose import analyze_unified_prose, interpret_unified_prose
__all__ += ['analyze_unified_prose','interpret_unified_prose']

# CERT95: exact typed context for bounded direct requests; no effect authorization.
from rc6.contextual_workflow import (context_descriptor, compile_contextual_workflow,
                                     verify_contextual_workflow)
__all__ += ['context_descriptor','compile_contextual_workflow','verify_contextual_workflow']

# CERT96: explicit nested workflow scope and host-local temporal context.
from rc6.contextual_workflow_v2 import (context_descriptor_v2, compile_contextual_workflow_v2,
                                        verify_contextual_workflow_v2)
__all__ += ['context_descriptor_v2','compile_contextual_workflow_v2','verify_contextual_workflow_v2']
