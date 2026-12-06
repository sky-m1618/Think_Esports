# ARCHITECTURE.md — Schema, API Contracts & State Machine

## 1. Scrim Lifecycle State Machine
- `DRAFT` -> Admin creates tournament/scrim block (hidden from public).
- `OPEN_REGISTRATION` -> Publicly visible; verified squads (min 4 players) can book slots up to `max_slots`.
- `LOCKED` -> Automatically or manually closed when `booked_slots == max_slots` or registration closes.
- `LIVE_MATCH` -> Active match window. Room ID & Password become visible to confirmed squad members starting at `start_time - 15 minutes`.
- `PENDING_AUDIT` -> Captains submit placement rank + finishes + screenshot URL.
- `COMPLETED` -> Admin approves results; public standings are locked and sorted.

## 2. Critical Business Rules
- **Room ID Gate:** `GET /api/tournaments/<id>/lobby` MUST return `room_id: null` and `room_password: null` unless:
  1. Authenticated user is the organizer/admin, OR
  2. Authenticated user belongs to a `Squad` with a `CONFIRMED` `SlotBooking` for that tournament AND `now_utc >= start_time - timedelta(minutes=15)`.
- **Slot Race Condition:** `POST /api/slots/book` must check active bookings inside a DB transaction and return `409 Conflict` if `booked_count >= max_slots` or if the squad already booked this tournament.
- **Tie-Breaker Order:** `total_points` DESC -> `wwcd_count` DESC -> `placement_points` DESC -> `finish_points` DESC -> `last_match_rank` ASC.

## 3. REST API Contracts

### Auth (`/api/auth`)
- `POST /api/auth/register` -> `{ username, email, password, role? }` -> `201 { access_token, user }`
- `POST /api/auth/login` -> `{ email, password }` -> `200 { access_token, user }`
- `GET /api/auth/me` -> Headers: `Authorization: Bearer <token>` -> `200 { id, username, email, role, squad }`

### Squads (`/api/squads`)
- `POST /api/squads` -> `{ name, tag, players: [{ ign, bgmi_uid, role, is_sub }] }` -> `201 { squad }` (Enforces unique `bgmi_uid` across platform).
- `GET /api/squads/my` -> `200 { squad }`

### Tournaments (`/api/tournaments`)
- `GET /api/tournaments` -> Query: `?status=OPEN_REGISTRATION` -> `200 { tournaments: [...] }`
- `POST /api/tournaments` (Admin only) -> `{ title, map_name, start_time, max_slots, points_table? }` -> `201 { tournament }`
- `PATCH /api/tournaments/<id>/room` (Admin only) -> `{ room_id, room_password, status? }` -> `200 { tournament }`
- `GET /api/tournaments/<id>/lobby` -> `200 { tournament_id, status, room_id, room_password, slot_number }`

### Slots (`/api/slots`)
- `POST /api/slots/book` -> `{ tournament_id }` -> `201 { booking }` (Requires user's squad to have >= 4 active players).
- `DELETE /api/slots/<booking_id>` -> `200 { message }` (Allowed only before `start_time - 30 mins`).

### Standings & Results (`/api/standings`)
- `POST /api/standings/submit` -> `{ tournament_id, match_number, placement_rank, finishes, screenshot_url? }` -> `201 { result }`
- `PATCH /api/standings/<result_id>/approve` (Admin only) -> `{ placement_rank, finishes, is_approved: true }` -> `200 { result }`
- `GET /api/standings/<tournament_id>` (Public) -> `200 { tournament_title, standings: [{ rank, squad_name, squad_tag, matches_played, wwcd, placement_pts, finish_pts, total_pts }] }`
