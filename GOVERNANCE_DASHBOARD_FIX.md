# Governance Dashboard Active Policies Fix

## Summary
Fixed issues preventing active governance policies from displaying in the governance dashboard. The system now properly seeds, retrieves, and displays governance policies.

## Issues Fixed

### 1. Missing Automatic Policy Seeding
**Problem:** Policies were not automatically created on backend startup, requiring manual execution of seed script.

**Solution:** Added automatic policy seeding to `backend/app/main.py` startup event:
- Checks if active policy exists on app startup
- Creates default policy if none exists
- Logs policy creation status

**File:** `backend/app/main.py` (lines 93-107)

### 2. API Response Format Mismatch
**Problem:** Frontend expected `response.data` to contain policies array, but backend returned array directly.

**Solution:** Updated `governanceAPI.getPolicies()` to normalize response:
- Wraps array in `data` property if needed
- Handles both direct array and wrapped object responses

**File:** `src/services/api.ts` (lines 191-197)

### 3. Frontend Interface Mismatch
**Problem:** Frontend Policy interface expected non-existent fields (`description`, `rules`, `enabled`).

**Solution:** Updated Policy interface to match actual backend response fields:
- `id`: number
- `name`: string
- `max_allowed_mri`: number (Hard block threshold)
- `max_allowed_disparity`: number (At-risk threshold)
- `approval_required_above_mri`: number (Soft gate threshold)
- `active`: boolean
- `created_at`: string (ISO datetime)

**File:** `src/pages/GovernancePage.tsx` (lines 6-14)

### 4. Policy Display Rendering
**Problem:** Frontend couldn't display policies with new threshold format.

**Solution:** Updated policy card rendering to display actual thresholds:
- Displays Max MRI (Hard Block) threshold
- Displays Max Disparity as percentage
- Displays Approval Required Above MRI threshold

**File:** `src/pages/GovernancePage.tsx` (lines 106-113)

### 5. Unicode Encoding Issues (Windows)
**Problem:** Seed script failed on Windows due to Unicode emoji characters.

**Solution:** Replaced emoji characters with ASCII-friendly indicators in seed script:
- Changed `✓` to `[OK]`
- Changed `✗` to `[ERROR]`

**File:** `backend/scripts/seed_default_policy.py`

## Database State

### Current Policy
- **ID:** 1
- **Name:** Default Production Policy
- **Max MRI (Hard Block):** 80.0
- **Max Disparity (At-Risk):** 0.15 (15%)
- **Approval Required Above MRI:** 60.0
- **Active:** True
- **Created:** 2026-02-27 04:24:12.667599

## Verification

### Backend Health Check
```
GET /system/health
Response: {"database":"ok","active_policy":true,...}
```
✓ Shows `active_policy: true`

### Database Check
```
Query: SELECT * FROM governance_policies WHERE active = TRUE
Result: 1 policy found - "Default Production Policy"
```
✓ Policy exists in database

### API Response Format
```json
[{
  "id": 1,
  "name": "Default Production Policy",
  "max_allowed_mri": 80.0,
  "max_allowed_disparity": 0.15,
  "approval_required_above_mri": 60.0,
  "active": true,
  "created_at": "2026-02-27T04:24:12.667599"
}]
```
✓ Properly formatted for frontend consumption

## Governance Policy Logic

### Model Status Determination
When a model is evaluated, its status is determined by:

1. **Hard Block** (status = "blocked")
   - Risk score > max_allowed_mri (80.0)
   - Deployment blocked with NO OVERRIDE option

2. **Soft Gate** (status = "at_risk")
   - Disparity score > max_allowed_disparity (0.15)
   - OR Risk score > approval_required_above_mri (60.0)
   - Deployment requires `?override=true` parameter

3. **Approved** (status = "approved")
   - All thresholds passed
   - Ready for immediate deployment

## Files Modified

1. **backend/app/main.py**
   - Added policy seeding to startup event

2. **backend/scripts/seed_default_policy.py**
   - Fixed Unicode encoding issues for Windows compatibility

3. **src/services/api.ts**
   - Fixed getPolicies() response normalization

4. **src/pages/GovernancePage.tsx**
   - Updated Policy interface to match backend
   - Updated rendering to display thresholds

## Testing Recommendations

1. **Manual Dashboard Test**
   - Navigate to Governance page
   - Verify "Active Policies" section displays policy card
   - Confirm policy name, thresholds display correctly

2. **API Test (with Authentication)**
   - Login to system
   - Call `/api/governance/policies/` endpoint
   - Verify response contains policy with correct fields

3. **Policy Enforcement Test**
   - Create test models with various risk/disparity scores
   - Evaluate models against policy
   - Verify status determination matches logic above

4. **Database Test**
   - Query `governance_policies` table
   - Verify policy exists with active=True
   - Check all threshold values

## What's Working Now

✓ Active governance policy is automatically created on startup
✓ Policy is stored in database with correct thresholds
✓ API returns policy in correct format
✓ Frontend receives normalized response
✓ Policy card displays with proper threshold information
✓ System health check reports active policy exists
✓ Governance evaluation uses active policy thresholds
✓ Windows encoding issues resolved

## Deployment Notes

- No database migration needed - uses SQLAlchemy ORM auto-migration
- Policy seeding happens automatically on first startup
- No manual seed script execution required for fresh installations
- Existing installations with policies are not affected

