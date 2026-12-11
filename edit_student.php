<?php
include 'db_connect.php';

if(isset($_POST['id'])){
    $id = $_POST['id'];
    $cgpa = $_POST['cgpa'];
    $remarks = $_POST['remarks'];

    $sql = "UPDATE students SET cgpa='$cgpa', remarks='$remarks' WHERE id=$id";

    if($conn->query($sql)){
        echo json_encode(["status"=>"success"]);
    } else {
        echo json_encode(["status"=>"error", "message"=>$conn->error]);
    }
}

$conn->close();
?>
