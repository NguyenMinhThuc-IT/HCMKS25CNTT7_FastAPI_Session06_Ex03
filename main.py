from fastapi import FastAPI, HTTPException, status

app = FastAPI(
    title="API Quản lý phòng học",
    description="CRUD phòng học và lịch đặt phòng",
    version="1.0.0"
)

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

VALID_ROOM_STATUS = ["AVAILABLE", "IN_USE", "MAINTENANCE"]
VALID_SLOTS = ["MORNING", "AFTERNOON", "EVENING"]

# ------------------- CRUD phòng học -------------------

@app.post("/rooms", tags=["Room"], status_code=status.HTTP_201_CREATED)
def add_room(code: str, name: str, capacity: int, status: str):
    if not name.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tên phòng không được rỗng")
    if capacity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sức chứa phải > 0")
    if status not in VALID_ROOM_STATUS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Trạng thái phòng không hợp lệ")
    if any(r["code"] == code for r in rooms):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Code phòng đã tồn tại")

    new_id = max(r["id"] for r in rooms) + 1 if rooms else 1
    new_room = {"id": new_id, "code": code, "name": name, "capacity": capacity, "status": status}
    rooms.append(new_room)
    return {"status_code": status.HTTP_201_CREATED, "message": "Thêm phòng thành công", "data": new_room}

@app.get("/rooms", tags=["Room"], status_code=status.HTTP_200_OK)
def get_rooms(keyword: str = None, status: str = None, min_capacity: int = None):
    result = rooms
    if keyword:
        result = [r for r in result if keyword.lower() in r["code"].lower() or keyword.lower() in r["name"].lower()]
    if status:
        result = [r for r in result if r["status"] == status]
    if min_capacity is not None:
        result = [r for r in result if r["capacity"] >= min_capacity]
    return {"status_code": status.HTTP_200_OK, "message": "Danh sách phòng học", "data": result}

@app.get("/rooms/{room_id}", tags=["Room"], status_code=status.HTTP_200_OK)
def get_room(room_id: int):
    room = next((r for r in rooms if r["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    return {"status_code": status.HTTP_200_OK, "message": "Chi tiết phòng học", "data": room}

@app.put("/rooms/{room_id}", tags=["Room"], status_code=status.HTTP_200_OK)
def update_room(room_id: int, code: str, name: str, capacity: int, status: str):
    room = next((r for r in rooms if r["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    if not name.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tên phòng không được rỗng")
    if capacity <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Sức chứa phải > 0")
    if status not in VALID_ROOM_STATUS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Trạng thái phòng không hợp lệ")
    if any(r["code"] == code and r["id"] != room_id for r in rooms):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Code phòng đã tồn tại")

    room.update({"code": code, "name": name, "capacity": capacity, "status": status})
    return {"status_code": status.HTTP_200_OK, "message": "Cập nhật phòng thành công", "data": room}

@app.delete("/rooms/{room_id}", tags=["Room"], status_code=status.HTTP_200_OK)
def delete_room(room_id: int):
    room = next((r for r in rooms if r["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    rooms.remove(room)
    return {"status_code": status.HTTP_200_OK, "message": "Xóa phòng thành công", "data": rooms}

@app.post("/room-bookings", tags=["Booking"], status_code=status.HTTP_201_CREATED)
def add_booking(room_id: int, class_name: str, student_count: int, date: str, slot: str):
    room = next((r for r in rooms if r["id"] == room_id), None)
    if not room:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Room not found")
    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Phòng không khả dụng")
    if student_count <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Số lượng học viên phải > 0")
    if student_count > room["capacity"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Số lượng vượt quá sức chứa phòng")
    if slot not in VALID_SLOTS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Slot không hợp lệ")
    if any(b["room_id"] == room_id and b["date"] == date and b["slot"] == slot for b in room_bookings):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phòng đã được đặt trùng lịch")

    new_id = max(b["id"] for b in room_bookings) + 1 if room_bookings else 1
    new_booking = {"id": new_id, "room_id": room_id, "class_name": class_name,
                   "student_count": student_count, "date": date, "slot": slot}
    room_bookings.append(new_booking)
    return {"status_code": status.HTTP_201_CREATED, "message": "Đặt phòng thành công", "data": new_booking}

@app.get("/room-bookings", tags=["Booking"], status_code=status.HTTP_200_OK)
def get_bookings():
    return {"status_code": status.HTTP_200_OK, "message": "Danh sách lịch đặt phòng", "data": room_bookings}
