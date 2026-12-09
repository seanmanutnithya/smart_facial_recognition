def owner_splitter(owner:str):
    name,student_id = owner.rsplit("-",1)
    return name, student_id