import 'dart:convert';
import 'package:http/http.dart' as http;
import 'patient.dart';


class ApiService {
  // ✅ Base URL in ONE place
  static const String baseUrl = "http://127.0.0.1:8000"; 
  
  // 👉 For iOS Simulator use: "http://127.0.0.1:8000"
  // 👉 For Physical Device use: "http://<your-local-ip>:8000"

  // ---------------------------
  // Patient Login
  // ---------------------------
  static Future<Patient?> login(String patientId) async {
  final uri = Uri.parse("$baseUrl/patient/login");
  final request = http.MultipartRequest("POST", uri);
  request.fields['patient_id'] = patientId;

  final response = await request.send();
  final res = await http.Response.fromStream(response);

  if (res.statusCode == 200) {
    final data = json.decode(res.body);
    if (data['success'] == true) {
      return Patient.fromJson(data);  // ✅ Safe parsing
    } else {
      return null;
    }
  } else {
    throw Exception("Login failed with status ${res.statusCode}");
  }
}

  // ---------------------------
  // Save Profile (with optional file upload)
  // ---------------------------
  static Future<Map<String, dynamic>> saveProfile(
    String patientId,
    Map<String, String> profileData, {
    String? filePath,
    String? fileName,
  }) async {
    final uri = Uri.parse("$baseUrl/patient/profile/save/$patientId");
    final request = http.MultipartRequest("POST", uri);

    // add text fields
    profileData.forEach((key, value) {
      request.fields[key] = value;
    });

    // add file if provided
    if (filePath != null && fileName != null) {
      request.files.add(await http.MultipartFile.fromPath(
        'file', // ✅ match FastAPI param name (use 'file' if your endpoint uses UploadFile)
        filePath,
        filename: fileName,
      ));
    }

    final response = await request.send();
    final res = await http.Response.fromStream(response);

    if (res.statusCode == 200) {
      return json.decode(res.body);
    } else {
      throw Exception("Save profile failed with status ${res.statusCode}");
    }
  }

  // ---------------------------
  // Dashboard (Patient Overview)
  // ---------------------------
  static Future<Map<String, dynamic>> getDashboard(String patientId) async {
    final uri = Uri.parse("$baseUrl/patient/dashboard/$patientId");
    final res = await http.get(uri);

    if (res.statusCode == 200) {
      return json.decode(res.body);
    } else {
      throw Exception("Dashboard fetch failed with status ${res.statusCode}");
    }
  }

  // ---------------------------
  // Daily Check-in
  // ---------------------------
  static Future<Map<String, dynamic>> postCheckin(
    String patientId, {
    required int moodScore,
    required String exerciseDone,
    required int sleepHours,
    required int painLevel,
    int fatigueLevel = 0,
    int? weight,
  }) async {
    final uri = Uri.parse("$baseUrl/patient/checkin/$patientId");
    final request = http.MultipartRequest("POST", uri);

    request.fields['mood_score'] = moodScore.toString();
    request.fields['exercise_done'] = exerciseDone;
    request.fields['sleep_hours'] = sleepHours.toString();
    request.fields['pain_level'] = painLevel.toString();
    request.fields['fatigue_level'] = fatigueLevel.toString();
    if (weight != null) request.fields['weight'] = weight.toString();

    final streamed = await request.send();
    final res = await http.Response.fromStream(streamed);

    if (res.statusCode == 200) {
      return json.decode(res.body);
    } else {
      throw Exception("Check-in failed: ${res.statusCode}");
    }
  }

  // ---------------------------
  // Upload Prescription
  // ---------------------------
  static Future<Map<String, dynamic>> uploadPrescription(
    String patientId,
    String filePath,
    String fileName,
  ) async {
    final uri = Uri.parse("$baseUrl/prescription/upload/$patientId");
    final request = http.MultipartRequest("POST", uri);

    request.files.add(await http.MultipartFile.fromPath(
      'file', // ✅ keep consistent with FastAPI endpoint
      filePath,
      filename: fileName,
    ));

    final streamed = await request.send();
    final res = await http.Response.fromStream(streamed);

    if (res.statusCode == 200) {
      return json.decode(res.body);
    } else {
      throw Exception("Upload prescription failed: ${res.statusCode}");
    }
  }
}


  // POST checkin
 
