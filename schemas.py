from pydantic import BaseModel


class CreateMemberRequest(BaseModel):
    name: str
    
class CreateTrainerRequest(BaseModel):
    name: str
    specialty: str

class CreateCourseRequest(BaseModel):
    name: str
    date: str
    duration: int
    trainer_id: int

class AddStudentToClass(BaseModel):
    member_id: int

class UpdateMemberRequest(BaseModel):
    name: str | None = None
    active: bool | None = None

class UpdateTrainerRequest(BaseModel):
    name: str | None = None
    specialty: str | None = None

class UpdateCourseRequest(BaseModel):
    name: str | None = None
    date: str | None = None
    duration: int | None = None

class GetMemberResponse(BaseModel):
    name: str
    courses: list[str]

class GetCourseResponse(BaseModel):
    name: str
    members: list[str]
    trainer: str
    date: str
    duration: int
    
class GetCourseAttendanceResponse(BaseModel):
    course_name: str
    attendance: int

class GetTrainerAttendanceResponse(BaseModel):
    name: str
    total_attendance: int
