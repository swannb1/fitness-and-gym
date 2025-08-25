from sqlmodel import Field, Relationship, SQLModel


#attendance
class Attendance(SQLModel, table=True):
    member_id: int | None = Field(foreign_key="member.id", primary_key=True)
    course_id: int | None = Field(foreign_key="course.id", primary_key=True)

#members
class Member(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    name: str
    courses: list["Course"] = Relationship(back_populates="members", link_model=Attendance)
    active: bool = True

#trainers
class Trainer(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    name: str
    specialty: str
    courses: list["Course"] = Relationship(back_populates="trainer")

#courses
class Course(SQLModel, table=True):
    id: int | None = Field(primary_key=True)
    name: str
    trainer_id: int = Field(foreign_key="trainer.id")
    trainer: Trainer = Relationship(back_populates="courses")
    members: list["Member"] = Relationship(back_populates="courses", link_model=Attendance)
    date: str
    duration: int