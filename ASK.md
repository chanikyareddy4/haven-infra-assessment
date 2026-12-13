# ASK.md

Fill this in before you write any B2 code.

List up to five questions you would ask the product owner about B2 (the access check and the
cost-tagging check). Next to each one, write the assumption you'll build on until you get an
answer.

| # | Question | Assumption I'll make |
|---|---|---|
| 1 | Can a `PropertyManager` ever be restricted to a subset of properties within a `LandlordAccount`, or assigned to multiple `LandlordAccount`s? | Per `README.md`, a `PropertyManager` is scoped to exactly one `LandlordAccount` and has access to screening reports for all tenants under all properties belonging to that account. |
| 2 | If a `ScreeningReport` has an unknown `tenant_id`, or a `Tenant` has an unknown `property_id`, should `can_access_screening_report` fail open or fail closed? | Fail closed: return `False` whenever any record or ID in the `ScreeningReport -> Tenant -> Property -> LandlordAccount` chain is missing or blank. |
| 3 | Should `cost_tag_check.py` validate that `landlord_account_id` matches a specific format or known account registry, or only that it is non-blank? | Validate that `landlord_account_id` is present and non-blank (non-empty after stripping whitespace) in effective tags, without coupling the static plan check to a live account registry. |
| 4 | Are shared/platform resources (like central audit log buckets) ever exempt from `landlord_account_id` tagging? | No exemptions: every taggable resource with `create` or `update` actions must carry a non-blank `landlord_account_id` (e.g., via provider `default_tags` or explicit resource tags). |
| 5 | When both `tags` and `tags_all` exist on `change.after`, should `tags_all` always take precedence even if `tags` is `{}` or `null`? | Yes: `tags_all` represents Terraform's effective tags (including provider `default_tags`), so read `tags_all` whenever the `tags_all` key is present, and `tags` otherwise. |
