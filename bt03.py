from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import Optional, Literal

app = FastAPI()

# Dữ liệu mẫu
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

# Model phòng học
class Room(BaseModel):
    code: str = Field(..., description="Mã phòng học")
    name: str = Field(..., min_length=1, description="Tên phòng học")
    capacity: int = Field(..., gt=0, description="Sức chứa phòng")
    status: Literal["AVAILABLE", "IN_USE", "MAINTENANCE"] = Field(..., description="Trạng thái phòng")

# Model đặt phòng
class RoomBooking(BaseModel):
    room_id: int = Field(..., description="ID phòng học")
    class_name: str = Field(..., min_length=1, description="Tên lớp học")
    student_count: int = Field(..., gt=0, description="Số lượng học viên")
    date: str = Field(..., description="Ngày đặt phòng (YYYY-MM-DD)")
    slot: Literal["MORNING", "AFTERNOON", "EVENING"] = Field(..., description="Ca học")



@app.post("/rooms", status_code=status.HTTP_201_CREATED)
def create_room(room: Room):
    for r in rooms:
        if r["code"] == room.code:
            raise HTTPException(status_code=400, detail="Code phòng đã tồn tại")
    new_id = len(rooms) + 1
    new_room = room.dict() | {"id": new_id}
    rooms.append(new_room)
    return {"message": "Thêm phòng học thành công", "data": new_room}

@app.get("/rooms", status_code=status.HTTP_200_OK)
def get_rooms(
    keyword: Optional[str] = Query(None, description="Tìm theo code hoặc name"),
    status: Optional[str] = Query(None, description="Lọc theo trạng thái phòng"),
    min_capacity: Optional[int] = Query(None, gt=0, description="Lọc phòng có sức chứa từ mức này trở lên")
):
    result = []
    for r in rooms:
        if keyword and keyword.lower() not in r["code"].lower() and keyword.lower() not in r["name"].lower():
            continue
        if status and r["status"] != status:
            continue
        if min_capacity and r["capacity"] < min_capacity:
            continue
        result.append(r)
    return {"message": "Danh sách phòng học", "data": result}

@app.get("/rooms/{room_id}", status_code=status.HTTP_200_OK)
def get_room(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            return {"message": "Chi tiết phòng học", "data": r}
    raise HTTPException(status_code=404, detail="Room not found")

@app.put("/rooms/{room_id}", status_code=status.HTTP_200_OK)
def update_room(room_id: int, room: Room):
    for i in range(len(rooms)):
        if rooms[i]["id"] == room_id:
            rooms[i] = room.dict() | {"id": room_id}
            return {"message": f"Cập nhật phòng {rooms[i]['code']} thành công"}
    raise HTTPException(status_code=404, detail="Room not found")

@app.delete("/rooms/{room_id}", status_code=status.HTTP_200_OK)
def delete_room(room_id: int):
    for i in range(len(rooms)):
        if rooms[i]["id"] == room_id:
            deleted_code = rooms[i]["code"]
            del rooms[i]
            return {"message": f"Xóa phòng {deleted_code} thành công"}
    raise HTTPException(status_code=404, detail="Room not found")



@app.post("/room-bookings", status_code=status.HTTP_201_CREATED)
def create_booking(booking: RoomBooking):
    # Kiểm tra phòng tồn tại
    room = next((r for r in rooms if r["id"] == booking.room_id), None)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")

    # Kiểm tra phòng khả dụng
    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Phòng không khả dụng")

    # Kiểm tra sức chứa
    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Số lượng học viên vượt quá sức chứa phòng")

    # Kiểm tra trùng lịch (cùng phòng, cùng ngày, cùng slot)
    for b in room_bookings:
        if b["room_id"] == booking.room_id and b["date"] == booking.date and b["slot"] == booking.slot:
            raise HTTPException(status_code=400, detail="Phòng đã được đặt cho ca này")

    new_id = len(room_bookings) + 1
    new_booking = booking.dict() | {"id": new_id}
    room_bookings.append(new_booking)
    return {"message": "Đặt phòng thành công", "data": new_booking}

@app.get("/room-bookings", status_code=status.HTTP_200_OK)
def get_bookings():
    return {"message": "Danh sách lịch đặt phòng", "data": room_bookings}
