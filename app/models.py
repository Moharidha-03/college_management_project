from django.db import models
from django.contrib.auth import get_user_model
user=get_user_model() 

class CourseModel(models.Model):
    course_name=models.CharField(max_length=300)
    course_fee=models.IntegerField()

class StudentModel(models.Model):
    course = models.ForeignKey(CourseModel, on_delete=models.CASCADE)
    student_name = models.CharField(max_length=300)
    stuent_age = models.IntegerField()
    student_address = models.CharField(max_length=300)
    stuent_phone = models.CharField(max_length=10, null=True)
    student_email = models.CharField(max_length=300)
    Image = models.ImageField(upload_to="image/")

class StaffModel(models.Model):
    staff=models.ForeignKey(user,on_delete=models.CASCADE)
    course=models.ForeignKey(CourseModel,on_delete=models.CASCADE)
    staff_gender=models.CharField(max_length=300)
    staff_address=models.CharField(max_length=300)
    staff_phone=models.CharField(max_length=10,null=True)
    staff_age=models.IntegerField()
    Image = models.ImageField(upload_to='staff_images/', default='image/img.jpg')