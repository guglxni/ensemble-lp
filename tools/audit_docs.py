"""Checked documentation workspace audit; not the EnsembleLP product."""

import json
import os
import re
import stat
import sys
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
JSON_FENCE = re.compile(r"^```json\s*$", re.MULTILINE)
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
MIN_PROBABILITY = Decimal("0.000001")
# Installed dependencies and generated output are not first-party documents.
# Retained research captures remain in scope unless explicitly classified there.
EXCLUDED_DOCUMENT_DIRS = frozenset({
    ".git", ".venv", "venv", "node_modules", "dist", "build", ".next",
    ".turbo", "coverage", "__pycache__", ".pytest_cache", ".mypy_cache",
    ".tox", ".eggs",
})


def _workspace_document_audit(root=ROOT):
    """Return contained ordinary documents and safe traversal findings."""
    root = Path(root)
    resolved_root = root.resolve()
    documents = []
    problems = []
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(name for name in dirnames if name not in EXCLUDED_DOCUMENT_DIRS)
        for filename in filenames:
            path = Path(directory) / filename
            if path.suffix.lower() != ".md":
                continue
            problem = _document_containment_problem(resolved_root, path)
            if problem:
                problem["document"] = path.relative_to(root).as_posix()
                problems.append(problem)
                continue
            if path.is_file():
                documents.append(path)
            else:
                problem = issue(
                    "unreadable_document",
                    "document cannot be read as a contained regular UTF-8 file",
                )
                problem["document"] = path.relative_to(root).as_posix()
                problems.append(problem)
    documents.sort(key=lambda path: path.relative_to(root).as_posix())
    problems.sort(key=lambda problem: problem["document"])
    return documents, problems


def workspace_documents(root=ROOT):
    """Return deterministic first-party Markdown paths, pruning generated trees."""
    documents, _ = _workspace_document_audit(root)
    return documents


def issue(code, detail, line=None):
    row = {"code": code, "detail": detail}
    if line is not None:
        row["line"] = line
    return row


def _document_containment_problem(root, document):
    if document.is_symlink():
        return issue("symlinked_document", "document symlinks are not audited")
    try:
        document.resolve().relative_to(root)
    except (OSError, RuntimeError, ValueError):
        return issue("document_outside_workspace", "document resolves outside this workspace")
    return None


class _ContainedReadFailure(Exception):
    def __init__(self, code="unreadable_document", detail="document cannot be read as a contained regular UTF-8 file"):
        super().__init__(code)
        self.code = code
        self.detail = detail


def _same_file_identity(left, right):
    return (left.st_dev, left.st_ino) == (right.st_dev, right.st_ino)


def _matching_regular_files(*identities):
    return (
        all(stat.S_ISREG(identity.st_mode) for identity in identities)
        and all(_same_file_identity(identities[0], identity) for identity in identities[1:])
    )


def _contained_read_failure(root, path):
    problem = _document_containment_problem(root, path)
    if problem:
        return _ContainedReadFailure(problem["code"], problem["detail"])
    return _ContainedReadFailure()


def _open_contained_descriptor(root, relative):
    """Open a resolved relative path without following any path component."""
    if not getattr(os, "O_DIRECTORY", 0) or os.open not in getattr(os, "supports_dir_fd", set()):
        raise _ContainedReadFailure()
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directory_descriptors = []
    try:
        directory = os.open(root, directory_flags)
        directory_descriptors.append(directory)
        for part in relative.parts[:-1]:
            directory = os.open(part, directory_flags, dir_fd=directory)
            directory_descriptors.append(directory)
        return os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=directory)
    finally:
        for directory in reversed(directory_descriptors):
            try:
                os.close(directory)
            except OSError:
                pass


def _read_contained_text(root, path, *, missing_ok=False):
    """Read one contained regular file through a bound, no-follow descriptor."""
    root = Path(root).resolve()
    path = Path(path)
    try:
        lexical_stat = path.lstat()
    except FileNotFoundError:
        if missing_ok:
            containment_problem = _document_containment_problem(root, path)
            if containment_problem:
                raise _ContainedReadFailure(
                    containment_problem["code"], containment_problem["detail"]
                ) from None
            return None
        raise _ContainedReadFailure() from None
    except OSError as exc:
        raise _contained_read_failure(root, path) from exc
    if stat.S_ISLNK(lexical_stat.st_mode):
        raise _ContainedReadFailure("symlinked_document", "document symlinks are not audited")
    if not stat.S_ISREG(lexical_stat.st_mode):
        raise _ContainedReadFailure()
    containment_problem = _document_containment_problem(root, path)
    if containment_problem:
        raise _ContainedReadFailure(containment_problem["code"], containment_problem["detail"])

    try:
        resolved_path = path.resolve()
        relative = resolved_path.relative_to(root)
    except (OSError, RuntimeError, ValueError):
        raise _ContainedReadFailure(
            "document_outside_workspace", "document resolves outside this workspace"
        ) from None

    if not getattr(os, "O_NOFOLLOW", 0):
        raise _ContainedReadFailure()
    descriptor = None
    try:
        before_open = path.stat()
        resolved_before_open = resolved_path.stat()
        if not _matching_regular_files(lexical_stat, before_open, resolved_before_open):
            raise _ContainedReadFailure()
        descriptor = _open_contained_descriptor(root, relative)
        opened = os.fstat(descriptor)
        if not _matching_regular_files(before_open, resolved_before_open, opened):
            raise _ContainedReadFailure()
        containment_problem = _document_containment_problem(root, path)
        if containment_problem:
            raise _ContainedReadFailure(containment_problem["code"], containment_problem["detail"])
        current = path.stat()
        resolved_current = resolved_path.stat()
        if not _matching_regular_files(opened, current, resolved_current):
            raise _ContainedReadFailure()
        chunks = []
        while True:
            chunk = os.read(descriptor, 1024 * 1024)
            if not chunk:
                break
            chunks.append(chunk)
        current = path.stat()
        resolved_current = resolved_path.stat()
        if not _matching_regular_files(opened, current, resolved_current):
            raise _ContainedReadFailure()
        containment_problem = _document_containment_problem(root, path)
        if containment_problem:
            raise _ContainedReadFailure(containment_problem["code"], containment_problem["detail"])
        return b"".join(chunks).decode("utf-8")
    except _ContainedReadFailure:
        raise
    except (OSError, UnicodeError) as exc:
        raise _contained_read_failure(root, path) from exc
    finally:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except OSError:
                pass


def _valid_dns_hostname(hostname):
    if not isinstance(hostname, str) or not hostname or len(hostname) > 253:
        return False
    labels = hostname.split(".")
    return all(
        label and len(label) <= 63
        and re.fullmatch(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?", label)
        for label in labels
    )


def artifact_origin(root, document):
    """Resolve only explicitly classified retained reference captures.

    Ordinary project documents, including root documents, never receive an
    implicit website origin. This function does not fetch or establish the
    truth/reachability of an external artifact's upstream links.
    """
    root = Path(root).resolve()
    document = Path(document)
    containment_problem = _document_containment_problem(root, document)
    if containment_problem:
        return None, [containment_problem]
    metadata_path = root / "research" / "artifact-origins.json"
    try:
        metadata_text = _read_contained_text(root, metadata_path, missing_ok=True)
    except _ContainedReadFailure:
        return None, [issue("invalid_artifact_origin", "capture origin configuration is unreadable or invalid JSON")]
    if metadata_text is None:
        return None, []
    try:
        payload = json.loads(metadata_text)
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        return None, [issue("invalid_artifact_origin", "capture origin configuration is unreadable or invalid JSON")]
    if (not isinstance(payload, dict) or type(payload.get("schema_version")) is not int
            or payload.get("schema_version") != 1):
        return None, [issue("invalid_artifact_origin", "capture origin configuration must be a version 1 object")]
    path = document.resolve()
    research_root = (root / "research").resolve()
    rules = []
    malformed_rules = []
    for namespace in ("documents", "directories"):
        records = payload.get(namespace, {})
        if not isinstance(records, dict):
            malformed_rules.append(issue("invalid_artifact_origin", "capture origin mappings must be objects"))
            continue
        for relative, record in records.items():
            if not isinstance(relative, str) or not isinstance(record, dict):
                malformed_rules.append(issue("invalid_artifact_origin", "capture origin entries must name paths and object records"))
                continue
            candidate = (root / relative).resolve()
            if not candidate.is_relative_to(root):
                problem = issue("invalid_artifact_origin", "capture origin mapping path escapes the workspace")
                problem["mapping"] = relative
                malformed_rules.append(problem)
                continue
            if not candidate.is_relative_to(research_root):
                malformed_rules.append(issue("invalid_artifact_origin", "captured-reference origins are restricted to the research subtree"))
                continue
            origin = record.get("origin")
            try:
                parsed = urlsplit(origin) if isinstance(origin, str) else None
                port_valid = parsed is not None and parsed.port in (None, 443)
            except ValueError:
                parsed = None
                port_valid = False
            allowed_hosts = record.get("allowed_https_hostnames", [])
            if (not isinstance(allowed_hosts, list)
                    or any(not _valid_dns_hostname(hostname) for hostname in allowed_hosts)):
                problem = issue("invalid_artifact_origin", "allowed HTTPS hostnames must be lowercase DNS names")
                problem["mapping"] = relative
                malformed_rules.append(problem)
                continue
            if (record.get("classification") != "captured_reference" or not parsed or parsed.scheme != "https"
                    or not parsed.hostname or parsed.username is not None or parsed.password is not None
                    or not port_valid):
                problem = issue("invalid_artifact_origin", "capture origin must be an explicit HTTPS reference with captured_reference classification")
                problem["mapping"] = relative
                malformed_rules.append(problem)
                continue
            if parsed.query or parsed.fragment:
                malformed_rules.append(issue("invalid_artifact_origin", "capture origin must not include query or fragment components"))
                continue
            if namespace == "documents" and candidate == path or namespace == "directories" and path.is_relative_to(candidate):
                rules.append((len(candidate.parts), origin, frozenset(allowed_hosts)))
    if not rules and not malformed_rules:
        return None, []
    matching_problems = [problem for problem in malformed_rules
                         if not problem.get("mapping")
                         or path == (root / problem["mapping"]).resolve()
                         or path.is_relative_to((root / problem["mapping"]).resolve())
                         or not (root / problem["mapping"]).resolve().is_relative_to(root)]
    if matching_problems:
        return None, matching_problems
    if not rules:
        return None, malformed_rules
    _, origin, allowed_hosts = max(rules, key=lambda item: item[0])
    return (origin, allowed_hosts), []


def audit_links(root, document, text=None):
    root = root.resolve()
    origin_rule, origin_problems = artifact_origin(root, document)
    problems = []
    if origin_problems:
        metadata_unreadable = any(
            problem["detail"] == "capture origin configuration is unreadable or invalid JSON"
            for problem in origin_problems
        )
        if not metadata_unreadable or document.resolve().is_relative_to((root / "research").resolve()):
            return origin_problems
        problems.extend(origin_problems)
        origin_rule = None
    origin, allowed_hosts = origin_rule if origin_rule else (None, frozenset())
    if text is None:
        try:
            text = _read_contained_text(root, document)
        except _ContainedReadFailure as exc:
            return problems + [issue(exc.code, exc.detail)]
    for number, line in enumerate(text.splitlines(), 1):
        for match in LINK.finditer(line):
            token = match.group(1).strip()
            if token.startswith("<") and token.endswith(">"):
                token = token[1:-1]
            target = token.split("#", 1)[0].split("?", 1)[0]
            if not target:
                continue
            if origin:
                declared = urlsplit(origin)
                try:
                    candidate_url = urlsplit(target)
                    if not candidate_url.scheme:
                        if target.startswith("//"):
                            candidate_url = urlsplit(f"{declared.scheme}:{target}")
                        else:
                            candidate_url = urlsplit(urljoin(origin, target))
                except ValueError:
                    problems.append(issue("invalid_upstream_link", "captured link target is malformed", number))
                    problems[-1]["target"] = target
                    continue
                try:
                    valid_target_port = candidate_url.port in (None, 443)
                except ValueError:
                    valid_target_port = False
                safe_authority = (
                    candidate_url.username is None
                    and candidate_url.password is None
                    and candidate_url.hostname is not None
                    and valid_target_port
                    and candidate_url.scheme == "https"
                    and candidate_url.netloc.lower() == declared.netloc.lower()
                )
                allowed_authority = (
                    candidate_url.scheme == "https"
                    and candidate_url.hostname is not None
                    and candidate_url.hostname.lower() in allowed_hosts
                    and candidate_url.netloc.lower() in (
                        candidate_url.hostname.lower(),
                        f"{candidate_url.hostname.lower()}:443",
                    )
                )
                if safe_authority or allowed_authority:
                    continue
                problems.append(issue("invalid_upstream_link", "captured link cannot escape its declared HTTPS origin", number))
                problems[-1]["target"] = target
                continue
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("//"):
                continue
            candidate = (root / unquote(target.lstrip("/"))) if target.startswith("/") else document.parent / unquote(target)
            try:
                candidate.resolve().relative_to(root)
            except ValueError:
                problems.append(issue("target_outside_workspace", "link resolves outside this workspace", number))
                problems[-1]["target"] = target
                continue
            if not candidate.exists():
                problems.append(issue("missing_relative_target", "local link target is absent", number))
                problems[-1]["target"] = target
    return problems


def audit_json_fences(document, text=None, root=None):
    """Parse fenced blocks without relying on delimiter-count parity."""
    if text is None:
        read_root = Path(document).parent if root is None else root
        try:
            text = _read_contained_text(read_root, document)
        except _ContainedReadFailure as exc:
            return [issue(exc.code, exc.detail)]
    problems = []
    fence_pattern = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
    active = None
    payload = []
    start_line = 0

    def validate_json():
        try:
            parsed = json.loads("".join(payload))
            json.dumps(parsed, allow_nan=False)
        except (ValueError, TypeError):
            problems.append(issue("invalid_json_fence", "JSON block does not parse as finite JSON", start_line))

    for number, line in enumerate(text.splitlines(), 1):
        match = fence_pattern.match(line)
        if active is None:
            if match:
                marker, info = match.groups()
                language = info.strip().split(None, 1)[0].lower() if info.strip() else ""
                active = {"marker": marker[0], "length": len(marker), "json": language == "json"}
                start_line = number
                payload = []
            continue

        if active["json"]:
            if match:
                marker, info = match.groups()
                is_closer = marker[0] == active["marker"] and len(marker) >= active["length"]
                if is_closer and info.strip():
                    problems.append(issue("mismatched_json_fence", "JSON fence closing delimiter must not specify a language", start_line))
                    validate_json()
                    active = None
                    payload = []
                    continue
                if is_closer:
                    validate_json()
                    active = None
                    payload = []
                    continue
            payload.append(line + "\n")
            continue

        marker_match = re.match(r"^ {0,3}([`~]+)\s*$", line)
        if marker_match:
            marker = marker_match.group(1)
            if marker[0] == active["marker"] and len(marker) >= active["length"]:
                active = None

    if active:
        if active["json"]:
            problems.append(issue("unclosed_json_fence", "JSON fence is not closed before end of document", start_line))
            validate_json()
        else:
            problems.append(issue("unbalanced_code_fences", "code fence is not closed before end of document", start_line))
    return problems


def audit_skill_frontmatter(document, text=None, root=None):
    if text is None:
        read_root = Path(document).parent if root is None else root
        try:
            text = _read_contained_text(read_root, document)
        except _ContainedReadFailure as exc:
            return [issue(exc.code, exc.detail)]
    if not text.startswith("---\n"):
        return [issue("invalid_skill_frontmatter", "front matter must start at byte zero")]
    try:
        header, body = text[4:].split("\n---\n", 1)
    except ValueError:
        return [issue("invalid_skill_frontmatter", "closing delimiter is absent")]
    fields = dict(re.findall(r"^([a-z]+):\s*(.*?)\s*$", header, re.MULTILINE))
    required = {"name", "description", "version", "author", "license", "platforms", "metadata"}
    problems = [issue("invalid_skill_frontmatter", "required front matter is incomplete")] if not required <= fields.keys() or not body.strip() else []
    description = fields.get("description", "")
    if not 0 < len(description) <= 60 or not description.endswith("."):
        problems.append(issue("invalid_skill_description", "description must be at most sixty characters and end with a period"))
    return problems


def _fixture_decimal(value, field):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise ValueError(f"{field}: expected a finite numeric scalar")
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"{field}: invalid numeric scalar") from exc
    if not number.is_finite():
        raise ValueError(f"{field}: numeric scalar must be finite")
    return number


def _fixture_vector(fixture, field, bins, *, floor=None, allow_zero=False, positive=False):
    if field not in fixture:
        return None, {"field": field, "code": "missing_required_field"}
    vector = fixture[field]
    if not isinstance(vector, list) or len(vector) != bins:
        return None, {"field": field, "code": "wrong_vector_shape"}
    try:
        values = [_fixture_decimal(item, field) for item in vector]
    except ValueError as exc:
        return None, {"field": field, "code": "invalid_numeric_vector", "detail": str(exc)}
    if any(value < 0 if allow_zero else value <= 0 for value in values):
        return None, {"field": field, "code": "invalid_probability_vector"}
    if positive and any(value <= 0 for value in values):
        return None, {"field": field, "code": "invalid_probability_vector"}
    if floor is not None and any(value < floor for value in values):
        return None, {"field": field, "code": "below_probability_floor"}
    if sum(values) != 1:
        return None, {"field": field, "code": "mass_not_one"}
    return values, None


def _fixture_numeric_vector(fixture, field, length):
    if field not in fixture:
        return None, {"field": field, "code": "missing_required_field"}
    vector = fixture[field]
    if not isinstance(vector, list) or len(vector) != length:
        return None, {"field": field, "code": "wrong_vector_shape"}
    try:
        return [_fixture_decimal(item, field) for item in vector], None
    except ValueError as exc:
        return None, {"field": field, "code": "invalid_numeric_vector", "detail": str(exc)}


def _close_vectors(actual, expected, tolerance=Decimal("1e-18")):
    return len(actual) == len(expected) and all(abs(a - b) <= tolerance for a, b in zip(actual, expected))


def full_fixture_problems(fixture):
    """Validate the complete synthetic-fixture schema and internal relationships.

    Derived scores and weights are cross-checked against the declared formula;
    this is a consistency check, not an independent economic or product oracle.
    """
    if not isinstance(fixture, dict):
        return [{"field": "fixture", "code": "invalid_fixture_object"}]
    problems = []
    required = (
        "schema_version", "kind", "bins", "q_A_initial", "q_A_deliberate_change", "q_B",
        "prior_weights", "observed_outcome_for_math_example", "eta", "tau", "loss_cap_D",
        "uniform_reference", "ensemble_initial", "ensemble_changed", "scores_relative_nats",
        "losses", "weights_after_round", "fixed_point_status",
    )
    for field in required:
        if field not in fixture:
            problems.append({"field": field, "code": "missing_required_field"})
    if problems:
        return problems

    schema_version = fixture.get("schema_version")
    if type(schema_version) is not int or schema_version != 1:
        problems.append({"field": "schema_version", "code": "invalid_schema_version"})
    if not isinstance(fixture["kind"], str) or "synthetic" not in fixture["kind"].lower() or "market" not in fixture["kind"].lower():
        problems.append({"field": "kind", "code": "invalid_fixture_kind"})
    expected_bins = ["far-below", "below", "center", "above", "far-above"]
    if fixture["bins"] != expected_bins:
        problems.append({"field": "bins", "code": "invalid_bin_names"})
    disclaimer = fixture["fixed_point_status"]
    if not isinstance(disclaimer, str) or "illustrative" not in disclaimer.lower() or "solidity" not in disclaimer.lower():
        problems.append({"field": "fixed_point_status", "code": "missing_nonproduction_disclaimer"})

    with localcontext() as context:
        context.prec = 80
        q_fields = ("q_A_initial", "q_A_deliberate_change", "q_B")
        vectors = {}
        for field in q_fields:
            values, error = _fixture_vector(fixture, field, 5, floor=MIN_PROBABILITY)
            if error:
                problems.append(error)
            else:
                vectors[field] = values
        for field in ("prior_weights",):
            values, error = _fixture_vector(fixture, field, 2, positive=True)
            if error:
                problems.append(error)
            else:
                vectors[field] = values
        values, error = _fixture_vector(fixture, "observed_outcome_for_math_example", 5, allow_zero=True)
        if error:
            problems.append(error)
        elif sum(values) != 1:
            problems.append({"field": "observed_outcome_for_math_example", "code": "mass_not_one"})
        else:
            vectors["observed_outcome_for_math_example"] = values
        values, error = _fixture_vector(fixture, "uniform_reference", 5, floor=MIN_PROBABILITY)
        if error:
            problems.append(error)
        elif values != [Decimal("0.2")] * 5:
            problems.append({"field": "uniform_reference", "code": "not_uniform_reference"})
        else:
            vectors["uniform_reference"] = values

        scalars = {}
        for field in ("eta", "tau", "loss_cap_D"):
            try:
                scalars[field] = _fixture_decimal(fixture[field], field)
            except ValueError as exc:
                problems.append({"field": field, "code": "invalid_numeric_scalar", "detail": str(exc)})
        if "eta" in scalars and scalars["eta"] <= 0:
            problems.append({"field": "eta", "code": "invalid_parameter_domain"})
        if "tau" in scalars and not Decimal(0) <= scalars["tau"] <= Decimal(1):
            problems.append({"field": "tau", "code": "invalid_parameter_domain"})
        if "loss_cap_D" in scalars and scalars["loss_cap_D"] < 0:
            problems.append({"field": "loss_cap_D", "code": "invalid_parameter_domain"})

        derived_specs = {
            "ensemble_initial": (5, "nonnegative"),
            "ensemble_changed": (5, "nonnegative"),
            "scores_relative_nats": (2, "signed"),
            "losses": (2, "signed"),
            "weights_after_round": (2, "positive"),
        }
        derived = {}
        for field, (length, domain) in derived_specs.items():
            values, error = _fixture_numeric_vector(fixture, field, length)
            if error:
                problems.append(error)
                continue
            if domain == "nonnegative" and any(value < 0 for value in values):
                problems.append({"field": field, "code": "invalid_numeric_domain"})
                continue
            if domain == "positive" and any(value <= 0 for value in values):
                problems.append({"field": field, "code": "invalid_probability_vector"})
                continue
            if domain in ("nonnegative", "positive") and sum(values) != 1:
                problems.append({"field": field, "code": "mass_not_one"})
                continue
            derived[field] = values
        for field in ("ensemble_initial", "ensemble_changed"):
            if field in derived and any(value < MIN_PROBABILITY for value in derived[field]):
                problems.append({"field": field, "code": "below_probability_floor"})
        if "weights_after_round" in derived and any(value <= 0 for value in derived["weights_after_round"]):
            problems.append({"field": "weights_after_round", "code": "invalid_probability_vector"})

        if len(vectors) == 6 and all(key in derived for key in derived_specs) and len(scalars) == 3:
            try:
                q0, qchange, qb = (vectors[name] for name in q_fields)
                prior = vectors["prior_weights"]
                observed = vectors["observed_outcome_for_math_example"]
                ref = vectors["uniform_reference"]
                initial = [(q0[k] * prior[0] + qb[k] * prior[1]) for k in range(5)]
                changed = [(qchange[k] * prior[0] + qb[k] * prior[1]) for k in range(5)]
                scores = [sum(y * (q / r).ln() for y, q, r in zip(observed, forecast, ref)) for forecast in (q0, qb)]
                losses = [min(scalars["loss_cap_D"], max(-scalars["loss_cap_D"], -score)) for score in scores]
                eta, tau = scalars["eta"], scalars["tau"]
                raw = [(Decimal(1) - tau) * prior[i] * (-eta * losses[i]).exp() + tau * prior[i] for i in range(2)]
                normalizer = sum(raw)
                weights = [raw[0] / normalizer, Decimal(1) - raw[0] / normalizer]
                expected = {
                    "ensemble_initial": initial,
                    "ensemble_changed": changed,
                    "scores_relative_nats": scores,
                    "losses": losses,
                    "weights_after_round": weights,
                }
                for field, values in expected.items():
                    if field in derived and not _close_vectors(derived[field], values):
                        problems.append({"field": field, "code": "derived_value_mismatch"})
            except (ArithmeticError, InvalidOperation, OverflowError, ValueError):
                problems.append({"field": "derived_values", "code": "invalid_derived_arithmetic"})
    return problems


def normalized_sums_and_floor(fixture):
    problems = []
    for field in ("q_A_initial", "q_A_deliberate_change", "q_B"):
        if field not in fixture:
            problems.append({"field": field, "code": "missing_vector"})
            continue
        vector = fixture[field]
        if not isinstance(vector, list) or len(vector) != 5:
            problems.append({"field": field, "code": "wrong_bin_count"})
            continue
        values = []
        valid = True
        for value in vector:
            try:
                number = Decimal(value)
            except (InvalidOperation, TypeError, ValueError):
                valid = False
                break
            if not number.is_finite():
                valid = False
                break
            values.append(number)
        if not valid:
            problems.append({"field": field, "code": "invalid_scalar"})
        elif sum(values) != 1:
            problems.append({"field": field, "code": "mass_not_one"})
        elif any(value < MIN_PROBABILITY for value in values):
            problems.append({"field": field, "code": "below_probability_floor"})
    return problems


def main():
    root = ROOT.resolve()
    fixture_path = root / "research" / "integrator" / "math-fixture.json"
    try:
        raw = _read_contained_text(root, fixture_path)
    except _ContainedReadFailure:
        fixture_problems = [{"field": "fixture", "code": "unreadable_fixture"}]
    else:
        try:
            fixture = json.loads(raw)
        except (UnicodeError, json.JSONDecodeError, RecursionError):
            fixture_problems = [{"field": "fixture", "code": "invalid_fixture_json"}]
        else:
            fixture_problems = full_fixture_problems(fixture)
    base = {
        "schema_version": 1,
        "scope": "documentation structure and the named synthetic mathematical fixture; not code compilation, tests of AMM behavior, factual-source verification, or deployment",
        "fixture_problems": fixture_problems,
        "audit_script": Path(__file__).resolve().relative_to(root).as_posix(),
    }
    if "--workspace" not in sys.argv[1:]:
        base["document_problems"] = []
        print(json.dumps(base, indent=2))
        return 1 if base["fixture_problems"] else 0

    documents, document_problems = _workspace_document_audit(root)
    for document in documents:
        safe_document = document.relative_to(root).as_posix()
        try:
            text = _read_contained_text(root, document)
        except _ContainedReadFailure as exc:
            problem = issue(exc.code, exc.detail)
            problem["document"] = safe_document
            document_problems.append(problem)
            continue
        for problem in (
            audit_links(root, document, text=text)
            + audit_json_fences(document, text=text, root=root)
        ):
            problem["document"] = safe_document
            document_problems.append(problem)
        if document.name == "SKILL.md":
            for problem in audit_skill_frontmatter(document, text=text, root=root):
                problem["document"] = safe_document
                document_problems.append(problem)
    base.update({
        "documents_scanned": len(documents),
        "documents": [path.relative_to(root).as_posix() for path in documents],
        "document_problems": document_problems,
    })
    print(json.dumps(base, indent=2))
    return 1 if base["fixture_problems"] or document_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
