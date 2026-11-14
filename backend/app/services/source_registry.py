"""
Statutory Source Version & Update Registry Service for LegalSaathi AI.
Maintains canonical sources, versions, effective dates, and amendment audit logs.
"""

import json
import os
import time
from datetime import datetime
from typing import List, Dict, Any, Optional

from app.models.schemas import StatuteSourceEntry, StatuteUpdateAuditRequest
from app.utils.logger import logger


class SourceRegistryService:
    def __init__(self, data_path: Optional[str] = None, audit_path: Optional[str] = None):
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        if not data_path:
            data_path = os.path.join(base_dir, "data", "legal_knowledge_base.json")
        if not audit_path:
            audit_path = os.path.join(base_dir, "data", "statute_update_audit.jsonl")

        self.data_path = data_path
        self.audit_path = audit_path

    def get_registered_statutes(self) -> List[StatuteSourceEntry]:
        """Extracts unique registered statutes from the knowledge base."""
        if not os.path.exists(self.data_path):
            return []

        with open(self.data_path, "r", encoding="utf-8") as f:
            records = json.load(f)

        statute_map: Dict[str, Dict[str, Any]] = {}
        for r in records:
            act = r.get("act_name", "Unknown")
            if act not in statute_map:
                statute_map[act] = {
                    "statute_id": r.get("document_id", "DOC"),
                    "act_name": act,
                    "short_title": r.get("provision_title", r.get("title", act)),
                    "canonical_source_url": r.get("official_source_url", ""),
                    "official_source_name": r.get("official_source_name", "India Code"),
                    "current_version": r.get("statute_version", "2024.1"),
                    "effective_date": r.get("effective_date", "Unknown"),
                    "last_verified_date": r.get("last_verified_date", "2024-07-01"),
                    "jurisdiction": r.get("jurisdiction", "India (National)"),
                    "state_jurisdiction": r.get("state_jurisdiction", "National"),
                    "repealed_predecessors": r.get("repealed_by_or_replaces"),
                    "amendment_count": len(r.get("amendment_history") or []),
                    "verification_status": r.get("verification_status", "verified"),
                    "verified_by": r.get("verified_by", "LegalSaathi Statutory Board")
                }

        entries = [StatuteSourceEntry(**data) for data in statute_map.values()]
        entries.sort(key=lambda s: s.act_name)
        return entries

    def update_statute_source(self, update_req: StatuteUpdateAuditRequest) -> Dict[str, Any]:
        """
        Updates statute metadata, version, and effective date, and records an audit log.
        Reloads the retrieval service dynamically.
        """
        if not os.path.exists(self.data_path):
            return {"success": False, "error": "Knowledge base file not found."}

        with open(self.data_path, "r", encoding="utf-8") as f:
            records = json.load(f)

        updated_count = 0
        target_act = None

        today_str = datetime.now().strftime("%Y-%m-%d")

        for r in records:
            if r.get("document_id") == update_req.statute_id or update_req.statute_id in r.get("act_name", ""):
                r["statute_version"] = update_req.new_version
                r["effective_date"] = update_req.effective_date
                r["official_source_url"] = update_req.official_source_url
                r["last_verified_date"] = today_str
                r["verified_by"] = update_req.verified_by

                history = r.get("amendment_history") or []
                history.append({
                    "date": today_str,
                    "gazette": f"Audit Update: v{update_req.new_version}",
                    "description": update_req.amendment_note
                })
                r["amendment_history"] = history
                updated_count += 1
                target_act = r.get("act_name")

        if updated_count == 0:
            return {"success": False, "error": f"No statute found matching ID or title '{update_req.statute_id}'."}

        # Save back to JSON
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)

        # Append to audit JSONL file
        audit_entry = {
            "timestamp": datetime.now().isoformat(),
            "statute_id": update_req.statute_id,
            "act_name": target_act,
            "new_version": update_req.new_version,
            "effective_date": update_req.effective_date,
            "source_url": update_req.official_source_url,
            "amendment_note": update_req.amendment_note,
            "verified_by": update_req.verified_by,
            "records_updated": updated_count
        }

        os.makedirs(os.path.dirname(self.audit_path), exist_ok=True)
        with open(self.audit_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(audit_entry, ensure_ascii=False) + "\n")

        # Dynamically reload retrieval service
        from app.services.legal_retrieval import legal_retrieval_service
        legal_retrieval_service.load_knowledge_base()

        logger.info("Statute '%s' updated to v%s. Reindexed knowledge base.", target_act, update_req.new_version)

        return {
            "success": True,
            "statute_id": update_req.statute_id,
            "act_name": target_act,
            "records_updated": updated_count,
            "new_version": update_req.new_version,
            "message": f"Successfully updated statute and reloaded retrieval index with {updated_count} record(s)."
        }


source_registry_service = SourceRegistryService()
