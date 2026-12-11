<?php
include 'db_connect.php';

if(isset($_POST['id'])){
    $id = $_POST['id'];
    $sql = "DELETE FROM students WHERE id = $id";
    if($conn->query($sql)){
        echo json_encode(["status"=>"success"]);
    } else {
        echo json_encode(["status"=>"error", "message"=>$conn->error]);
    }
}
$conn->close();
?>
