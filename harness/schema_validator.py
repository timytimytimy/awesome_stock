from __future__ import annotations

from typing import Any

from .models import ValidationResult


ALLOWED_ARTIFACT_TYPES = {
    "orchestration_plan", "hotspot_card", "scheme_card", "chokepoint_card", "company_pool",
    "company_product_card", "bear_case", "alternative_route", "evidence_audit",
    "market_crowding", "financial_governance", "debate", "score", "final_report",
    "dependency_gate_plan", "hotspot_cards", "scheme_cards", "chokepoint_cards",
    "branch_plan", "branch_card", "evidence_ledger", "source_digest",
    "constructive_response", "debate_issue_table", "arbiter_report", "compliance_audit",
}


class ArtifactValidator:
    def validate(self, artifact: dict[str, Any], producer_agent: str) -> ValidationResult:
        errors: list[str] = []
        warnings: list[str] = []
        artifact_type = artifact.get("artifact_type")
        artifact_id = artifact.get("artifact_id")
        if not artifact_id:
            errors.append("artifact missing artifact_id")
        if not artifact_type:
            errors.append("artifact missing artifact_type")
        elif artifact_type not in ALLOWED_ARTIFACT_TYPES:
            errors.append(f"unknown artifact_type: {artifact_type}")

        content = artifact.get("content") if isinstance(artifact.get("content"), dict) else artifact
        if artifact_type in {"scheme_card", "scheme_cards"}:
            cards = self._as_card_list(content, "scheme_cards")
            if artifact_type == "scheme_cards" and not cards:
                errors.append("scheme_cards requires non-empty scheme_cards/cards/content list")
            if artifact_type == "scheme_cards" and cards:
                warnings.append("scheme_cards accepted as batch artifact; it satisfies scheme_card stage gate")
            for idx, card in enumerate(cards, start=1):
                if not isinstance(card, dict):
                    errors.append(f"scheme_cards[{idx}] must be an object")
                    continue
                self._validate_scheme_card(card, errors, prefix=f"scheme_cards[{idx}].")
        elif artifact_type == "scheme_card":
            # Unreachable because scheme_card is handled above; retained for clarity if the set changes.
            self._validate_scheme_card(content, errors)
        elif artifact_type in {"chokepoint_card", "chokepoint_cards"}:
            cards = self._as_card_list(content, "chokepoint_cards")
            if artifact_type == "chokepoint_cards" and not cards:
                errors.append("chokepoint_cards requires non-empty chokepoint_cards/cards/content list")
            if artifact_type == "chokepoint_cards" and cards:
                warnings.append("chokepoint_cards accepted as batch artifact; it satisfies chokepoint_card stage gate")
            for idx, card in enumerate(cards, start=1):
                if not isinstance(card, dict):
                    errors.append(f"chokepoint_cards[{idx}] must be an object")
                    continue
                self._normalize_chokepoint_card_aliases(card)
                local_errors: list[str] = []
                self._require(card, local_errors, ["downstream_scheme", "scheme_requirement_creating_scarcity", "chain", "bottleneck_mechanism", "scarcity_evidence", "substitute_second_source_risk", "status", "confidence", "what_would_disprove"])
                if card.get("status") == "validated" and not card.get("scarcity_evidence"):
                    local_errors.append("validated chokepoint requires scarcity_evidence")
                if card.get("status") not in {None, "validated", "inferred", "hypothesis_only", "hypothesis-only", "concept_only"}:
                    local_errors.append(f"invalid chokepoint status: {card.get('status')}")
                errors.extend((f"chokepoint_cards[{idx}]." if artifact_type == "chokepoint_cards" else "") + e for e in local_errors)
        elif artifact_type == "branch_card":
            self._require(content, errors, ["branch_id", "theme", "time_window", "named_downstream_scheme", "status", "confidence_cap"])
            if content.get("status") not in {None, "scouting", "selected", "rejected", "deferred", "deep_dive", "completed"}:
                errors.append(f"invalid branch status: {content.get('status')}")
        elif artifact_type == "branch_plan":
            self._require(content, errors, ["selected_branch_ids", "rejected_branch_reasons", "branch_budgets"])
            self._require_nonempty_list(content, errors, "selected_branch_ids")
            self._validate_branch_breadth(content, errors, warnings)
        elif artifact_type == "company_product_card":
            self._require(content, errors, ["company", "ticker", "actual_product", "product_sources", "mapped_downstream_scheme", "mapped_subsystem_bom_process_item", "maturity", "source_backed_facts", "inferences_from_facts", "prior_knowledge_hypotheses", "product_fit_confidence", "evidence_gaps"])
            self._require_nonempty_list(content, errors, "product_sources")
            self._require_fact_split(content, errors)
        elif artifact_type == "evidence_ledger":
            self._normalize_ledger_aliases(content)
            self._require(content, errors, ["branch_id", "ledger_entries"])
            self._require_nonempty_list(content, errors, "ledger_entries")
            for idx, entry in enumerate(content.get("ledger_entries") or [], start=1):
                if not isinstance(entry, dict):
                    errors.append(f"ledger_entries[{idx}] must be an object")
                    continue
                self._require(entry, errors, ["claim_id", "branch_id", "claim_text", "claim_type", "source_id", "source_authority_rank", "quote_or_table_field", "retrieved_at", "supports", "confidence_before_audit"])
                if entry.get("source_authority_rank") in {"A4", "A5"} and entry.get("confidence_before_audit") == "high":
                    errors.append(f"ledger_entries[{idx}] A4/A5 source cannot support high confidence")
                if not entry.get("quote_or_table_field"):
                    errors.append(f"ledger_entries[{idx}] requires quote_or_table_field")
        elif artifact_type == "source_digest":
            self._require(content, errors, ["branch_id", "top_5_source_backed_facts", "top_5_gaps", "do_not_carry_forward"])
        elif artifact_type == "evidence_audit":
            self._normalize_evidence_audit_aliases(content)
            if isinstance(content.get("evidence_audit_table"), list) and content["evidence_audit_table"]:
                warnings.append("evidence_audit_table accepted as batch audit artifact")
            else:
                self._require(content, errors, ["claim", "evidence_used", "directly_proves_claim", "evidence_grade", "source_backed_facts", "inference", "hypothesis", "missing_evidence", "confidence_cap", "score_cap"])
            if content.get("evidence_grade") in {"weak", "mixed"} and content.get("score_cap") and int(content.get("score_cap")) > 70:
                errors.append("weak/mixed evidence audit cannot have score_cap above 70")
        elif artifact_type == "final_report":
            disclaimer = str(content.get("disclaimer", "")) + " " + str(content.get("content", ""))
            if "研究分析，不构成投资建议" not in disclaimer:
                errors.append("final_report missing mandatory disclaimer")
            referenced = content.get("referenced_claim_ids") or content.get("claim_ids") or []
            if not isinstance(referenced, list) or not referenced:
                errors.append("final_report requires non-empty referenced_claim_ids for claim-to-report trace")
            accepted_artifact_ids = content.get("accepted_artifact_ids") or []
            if not isinstance(accepted_artifact_ids, list) or not accepted_artifact_ids:
                errors.append("final_report requires accepted_artifact_ids")
            if content.get("not_investment_advice") is False:
                errors.append("final_report not_investment_advice must not be false")
            if content.get("report_mode") and content.get("report_mode") not in {"research_priority", "watchlist", "incomplete_research_note"}:
                errors.append(f"invalid final_report report_mode: {content.get('report_mode')}")
        elif artifact_type in {"constructive_response", "debate_issue_table"}:
            self._require(content, errors, ["branch_id"])
            if artifact_type == "constructive_response" and not (content.get("accepted_downgrades") is not None and content.get("unresolved_disputes") is not None):
                errors.append("constructive_response requires accepted_downgrades and unresolved_disputes")
            if artifact_type == "debate_issue_table" and not (content.get("issues") or content.get("table")):
                errors.append("debate_issue_table requires issues/table")
        elif artifact_type == "compliance_audit":
            self._require(content, errors, ["compliance_status", "banned_language_found", "required_edits", "investment_boundary_checks"])
            if content.get("compliance_status") not in {None, "pass", "fail", "needs_edits"}:
                errors.append(f"invalid compliance_status: {content.get('compliance_status')}")
            if content.get("compliance_status") != "pass":
                errors.append("compliance_audit must have compliance_status: pass before release")
            if content.get("banned_language_found"):
                errors.append("compliance_audit cannot pass with banned_language_found entries")
            if content.get("required_edits"):
                errors.append("compliance_audit cannot pass with required_edits entries")
            checks = content.get("investment_boundary_checks") or {}
            if isinstance(checks, dict):
                for key in ["disclaimer_present", "no_buy_sell_hold_advice", "no_target_price", "no_position_sizing", "no_guaranteed_return", "kol_not_used_as_evidence"]:
                    if checks.get(key) is not True:
                        errors.append(f"compliance_audit failed check: {key}")
        elif artifact_type in {"bear_case", "alternative_route", "market_crowding", "financial_governance", "arbiter_report"}:
            if not (content.get("summary") or content.get("content") or content.get("memo") or content.get("issue")):
                errors.append(f"{artifact_type} requires summary/content/memo/issue")
        elif artifact_type == "company_pool":
            if not (content.get("companies") or content.get("table") or content.get("rows")):
                errors.append("company_pool requires companies/table/rows")
        elif artifact_type == "hotspot_card":
            self._require(content, errors, ["theme", "named_downstream_schemes"])

        if artifact_type in {"scheme_card", "chokepoint_card", "company_pool", "company_product_card", "evidence_ledger", "source_digest", "bear_case", "alternative_route", "evidence_audit", "market_crowding", "financial_governance", "constructive_response", "debate_issue_table"}:
            if "branch_id" not in content:
                warnings.append(f"{artifact_type} should include branch_id for branch isolation")

        if errors:
            return ValidationResult.repair(errors, warnings)
        return ValidationResult.accepted(warnings)

    def _validate_branch_breadth(self, content: dict[str, Any], errors: list[str], warnings: list[str]) -> None:
        selected = self._string_list(content.get("selected_branch_ids"))
        deferred = self._string_list(content.get("deferred_branch_ids"))
        rejected = self._branch_ids_from_reasons(content.get("rejected_branch_reasons"))
        rejected |= self._branch_ids_from_reasons(content.get("rejected_branches"))
        deferred_reasons = content.get("deferred_branch_reasons") or content.get("deferred_branches") or []
        deferred |= self._branch_ids_from_reasons(deferred_reasons)
        all_branches = selected | deferred | rejected

        looks_broad = bool(
            content.get("hotspot_universe")
            or content.get("industry_universe")
            or content.get("breadth_contract")
            or any("LOW" in b.upper() or "ALT" in b.upper() or "低空" in b for b in all_branches)
        )
        if not looks_broad:
            return

        if len(selected) == 1 and not deferred:
            errors.append("broad hotspot branch_plan selected only one branch and has no deferred_branch_ids/deferred_branch_reasons")
        if not (content.get("deferred_branch_reasons") or content.get("deferred_branches")):
            warnings.append("broad hotspot branch_plan should include deferred_branch_reasons so Agent 12 can preserve non-selected branches")
        if not (content.get("source_questions") or content.get("next_source_tasks")):
            warnings.append("broad hotspot branch_plan should include source_questions/next_source_tasks for deferred branches")

        low_alt_present = any(self._is_low_altitude_id_or_text(v) for v in all_branches)
        for field in ["hotspot_universe", "industry_universe", "deferred_branch_reasons", "rejected_branch_reasons", "source_questions"]:
            if self._contains_low_altitude(content.get(field)):
                low_alt_present = True
                break
        if not low_alt_present:
            warnings.append("broad China A-share hotspot screens should explicitly consider low-altitude economy as selected/deferred/rejected unless excluded by scope")

    def _string_list(self, value: Any) -> set[str]:
        if not isinstance(value, list):
            return set()
        return {str(v) for v in value if v is not None}

    def _branch_ids_from_reasons(self, value: Any) -> set[str]:
        out: set[str] = set()
        if not isinstance(value, list):
            return out
        for item in value:
            if isinstance(item, dict):
                branch_id = item.get("branch_id") or item.get("branch") or item.get("id") or item.get("theme")
                if branch_id:
                    out.add(str(branch_id))
            elif item is not None:
                out.add(str(item))
        return out

    def _is_low_altitude_id_or_text(self, value: str) -> bool:
        text = str(value).lower()
        return "lowalt" in text or "low-alt" in text or "low altitude" in text or "low-altitude" in text or "低空" in text

    def _contains_low_altitude(self, value: Any) -> bool:
        if value is None:
            return False
        if isinstance(value, str):
            return self._is_low_altitude_id_or_text(value)
        if isinstance(value, list):
            return any(self._contains_low_altitude(v) for v in value)
        if isinstance(value, dict):
            return any(self._contains_low_altitude(k) or self._contains_low_altitude(v) for k, v in value.items())
        return False

    def _validate_scheme_card(self, content: dict[str, Any], errors: list[str], prefix: str = "") -> None:
        local_errors: list[str] = []
        self._normalize_scheme_card_aliases(content)
        self._require(content, local_errors, ["scheme_name", "public_sources", "old_architecture", "new_architecture", "architecture_delta", "bom_process_material_equipment_test_map", "source_backed_facts", "inferences_from_facts", "prior_knowledge_hypotheses", "evidence_gaps"])
        self._require_nonempty_list(content, local_errors, "public_sources")
        self._require_nonempty_list(content, local_errors, "architecture_delta")
        self._require_nonempty_list(content, local_errors, "bom_process_material_equipment_test_map")
        self._require_fact_split(content, local_errors)
        errors.extend(prefix + e for e in local_errors)

    def _normalize_scheme_card_aliases(self, content: dict[str, Any]) -> None:
        if "inferences_from_facts" not in content and "inference_from_facts" in content:
            content["inferences_from_facts"] = content["inference_from_facts"]
        if "evidence_gaps" not in content and "evidence_gaps_next_sources" in content:
            content["evidence_gaps"] = content["evidence_gaps_next_sources"]
        for field in ["architecture_delta", "bom_process_material_equipment_test_map", "source_backed_facts", "inferences_from_facts", "prior_knowledge_hypotheses", "evidence_gaps"]:
            if field in content and isinstance(content[field], str):
                content[field] = [content[field]]
        if isinstance(content.get("bom_process_material_equipment_test_map"), dict):
            content["bom_process_material_equipment_test_map"] = [content["bom_process_material_equipment_test_map"]]

    def _normalize_chokepoint_card_aliases(self, content: dict[str, Any]) -> None:
        if "scheme_requirement_creating_scarcity" not in content and "scheme_requirement_that_creates_scarcity" in content:
            content["scheme_requirement_creating_scarcity"] = content["scheme_requirement_that_creates_scarcity"]
        if "what_would_disprove" not in content and "disproof_criteria" in content:
            content["what_would_disprove"] = content["disproof_criteria"]
        if "chain" not in content:
            chain_parts = []
            for field in ["first_order_link", "second_order_link", "third_order_link", "fourth_order_link"]:
                if content.get(field):
                    chain_parts.append({"order": field.replace("_link", ""), "item": content[field]})
            if chain_parts:
                content["chain"] = chain_parts

    def _normalize_ledger_aliases(self, content: dict[str, Any]) -> None:
        if "ledger_entries" not in content and "entries" in content:
            content["ledger_entries"] = content["entries"]
        if "branch_id" not in content and isinstance(content.get("ledger_entries"), list):
            for entry in content["ledger_entries"]:
                if isinstance(entry, dict) and entry.get("branch_id"):
                    content["branch_id"] = entry["branch_id"]
                    break

    def _normalize_evidence_audit_aliases(self, content: dict[str, Any]) -> None:
        if "evidence_grade" not in content and "directly_proves_verdict" in content:
            content["evidence_grade"] = "medium"
        if "confidence_cap" not in content and "imposed_caps" in content:
            content["confidence_cap"] = content["imposed_caps"]

    def _as_card_list(self, content: dict[str, Any], preferred_key: str) -> list[Any]:
        if isinstance(content.get(preferred_key), list):
            return content[preferred_key]
        if isinstance(content.get("cards"), list):
            return content["cards"]
        if isinstance(content.get("items"), list):
            return content["items"]
        if isinstance(content.get("content"), list):
            return content["content"]
        return [content]

    def _require(self, data: dict[str, Any], errors: list[str], fields: list[str]) -> None:
        for field in fields:
            if field not in data:
                errors.append(f"artifact missing field: {field}")

    def _require_nonempty_list(self, data: dict[str, Any], errors: list[str], field: str) -> None:
        value = data.get(field)
        if not isinstance(value, list) or not value:
            errors.append(f"artifact field {field} must be a non-empty list")

    def _require_fact_split(self, data: dict[str, Any], errors: list[str]) -> None:
        for field in ["source_backed_facts", "inferences_from_facts", "prior_knowledge_hypotheses"]:
            if field in data and not isinstance(data[field], list):
                errors.append(f"artifact field {field} must be a list")
