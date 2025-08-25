from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, func, desc

from database import get_db
from models import Member, Trainer, Course, Attendance
from schemas import CreateMemberRequest, CreateTrainerRequest, CreateCourseRequest, AddStudentToClass, UpdateMemberRequest, UpdateTrainerRequest, UpdateCourseRequest, GetMemberResponse, GetCourseResponse, GetCourseAttendanceResponse, GetTrainerAttendanceResponse

app = FastAPI()
router = APIRouter()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers={"*"}
)

###GET###
@router.get("/members", tags=["members"])
async def get_members(db: Session = Depends(get_db)) -> list[Member]:
    return db.exec(select(Member)).all()

@router.get("/members/active", tags=["members"])
async def get_active_members(db: Session = Depends(get_db)) -> list[Member]:
    return db.exec(select(Member).where(Member.active == True)).all()

@router.get("/courses/date", tags=["attendance"])
async def get_course_dates(db: Session = Depends(get_db)) -> str:
    statement = (
        select(
            Course.date,
            func.count(Course.id). label("count")
        )
        .group_by(Course.date)
        .order_by(desc("count"))
        )
    result = db.exec(statement).first()
    return result.date

@router.get("/members/{member_id}", tags=["members"])
async def get_member(member_id: int, db: Session = Depends(get_db)) -> GetMemberResponse:
    member: Member | None = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Member with id {member_id} not found")
    course_names: list[str] = []
    for course in member.courses:
        course_names.append(course.name)
    member_x : GetMemberResponse = GetMemberResponse(name=member.name, courses=course_names)
    return member_x
    
@router.get("/trainers", tags=["trainers"])
async def get_trainers(db: Session = Depends(get_db)) -> list[Trainer]:
    return db.exec(select(Trainer)).all()

@router.get("/trainers/{trainer_id}", tags=["trainers"])
async def get_trainer(trainer_id: int, db: Session = Depends(get_db)) -> Trainer:
    trainer: Trainer | None = db.get(Trainer, trainer_id)
    if trainer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Trainer with id {trainer_id} not found")
    return trainer
    
@router.get("/courses", tags=["courses"])
async def get_courses(db: Session = Depends(get_db)) -> list[Course]:
    return db.exec(select(Course)).all()

@router.get("/courses/{course_id}", tags=["courses"])
async def get_course(course_id: int, db: Session = Depends(get_db)) -> GetCourseResponse:
    course: Course | None = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Course with id {course_id} not found")
    member_names: list[str] = []
    trainer_name: str = course.trainer.name
    for member in course.members:
        member_names.append(member.name)
    course_x: GetCourseResponse = GetCourseResponse(name=course.name, members=member_names, trainer=trainer_name, date=course.date, duration=course.duration)
    return course_x

@router.get("/courses/{course_id}/member_name", tags=["courses"])
async def get_course_member_names(course_id: int, db: Session = Depends(get_db)) -> list[str]:
    course: Course | None = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Course with id {course_id} not found")
    names: list[str] = []
    for member in course.members:
        names.append(member.name)
        return names
    
@router.get("/courses/{course_id}/attendance", tags=["attendance"])
async def get_course_attendance(course_id: int, db: Session = Depends(get_db)) -> GetCourseAttendanceResponse:
    course: Course | None = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Course with id {course_id} not found")
    course_attendance: GetCourseAttendanceResponse = GetCourseAttendanceResponse(course_name=course.name, attendance=len(course.members))
    return course_attendance

@router.get("/trainer/{trainer_id}/attendance", tags=["attendance"])
async def get_trainer_attendance(trainer_id: int, db: Session = Depends(get_db)) -> GetTrainerAttendanceResponse:
    trainer: Trainer | None = db.get(Trainer, trainer_id)
    if trainer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Trainer with id {trainer_id} not found")
    attendance: int = 0
    for course in trainer.courses:
        attendance += len(course.members)
    trainer_attendance: GetTrainerAttendanceResponse = GetTrainerAttendanceResponse(name=trainer.name, total_attendance=attendance)
    return trainer_attendance


###POST###
@router.post("/members", status_code=status.HTTP_201_CREATED, tags=["members"])
async def create_member(create_member_request: CreateMemberRequest, db: Session = Depends(get_db)) -> int:
    member: Member = Member(name=create_member_request.name)
    db.add(member)
    db.commit()
    db.refresh(member)
    return member.id

@router.post("/trainers", status_code=status.HTTP_201_CREATED, tags=["trainers"])
async def create_trainer(create_trainer_request: CreateTrainerRequest, db: Session = Depends(get_db)) -> int:
    trainer: Trainer = Trainer(**create_trainer_request.model_dump())
    db.add(trainer)
    db.commit()
    db.refresh(trainer)
    return trainer.id

@router.post("/courses", status_code=status.HTTP_201_CREATED, tags=["courses"])
async def create_course(create_course_request: CreateCourseRequest, db: Session = Depends(get_db)) -> int:
    trainer: Trainer | None = db.get(Trainer, create_course_request.trainer_id)
    if trainer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Trainer with id {create_course_request.trainer_id} not found")
    course: Course = Course(**create_course_request.model_dump())
    db.add(course)
    db.commit()
    db.refresh(course)
    return course.id

@router.post("/courses/{course_id}/members", status_code=status.HTTP_201_CREATED, tags=["courses"])
async def add_member_to_course(course_id: int, request: AddStudentToClass, db: Session = Depends(get_db)) -> None:
    member: Member | None = db.get(Member, request.member_id)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Member with id {request.member_id} not found")
    course: Course | None = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Course with id {course_id} not found.")
    if member in course.members:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Student already in course")
    course.members.append(member)
    db.commit()




###Patch###
@router.patch("/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["members"])
async def update_member(member_id: int, update_member_request: UpdateMemberRequest, db: Session = Depends(get_db)) -> None:
    member: Member | None = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Member with id{member_id} not found")
    for field, value in update_member_request.model_dump(exclude_unset=True).items():
        setattr(member, field, value)
        db.commit()
        return

@router.patch("/trainers/{trainer_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["trainers"])
async def update_trainer(trainer_id: int, update_trainer_request: UpdateTrainerRequest, db: Session = Depends(get_db)) -> None:
    trainer: Trainer | None = db.get(Trainer, trainer_id)
    if trainer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Trainer with id {trainer_id} not found")
    for field, value in update_trainer_request.model_dump(exclude_unset=True).items():
        setattr(trainer, field, value)
        db.commit()
        return
    
@router.patch("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["courses"])
async def update_course(course_id: int, update_course_request: UpdateCourseRequest, db: Session = Depends(get_db)) -> None:
    course: Course | None = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Course with id {course_id} not found")
    for field, value in update_course_request.model_dump(exclude_unset=True).items():
        setattr(course, field, value)
        db.commit()
        return


###Delete###
@router.delete("/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["members"])
async def delete_member(member_id: int, db: Session = Depends(get_db)) -> None:
    member: Member | None = db.get(Member, member_id)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Member with id {member_id} not found")
    db.delete(member)
    db.commit()
    return

@router.delete("/trainers/{trainer_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["trainers"])
async def delete_trainer(trainer_id: int, db: Session = Depends(get_db)) -> None:
    trainer: Trainer | None = db.get(Trainer, trainer_id)
    if trainer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Trainer with id {trainer_id} not found")
    db.delete(trainer)
    db.commit()
    return

@router.delete("/courses/{course_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["courses"])
async def delete_course(course_id: int, db: Session = Depends(get_db)) -> None:
    course: Course | None = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Course with id {course_id} not found")
    db.delete(course)
    db.commit()
    return

app.include_router(router)