import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import '../models/patient_model.dart';

class ApiService {
  // CHANGE THIS TO YOUR BACKEND SERVER IP
  static const String baseUrl = 'http://127.0.0.1:8000';
  // For Android Emulator: http://10.0.2.2:8000
  // For iOS Simulator: http://localhost:8000
  // For Physical Device: Your computer's local IP (e.g., 192.168.x.x)

  // ============================================================
  // 🧬 CANCER PATIENT ENDPOINTS
  // ============================================================

  static Future<Map<String, dynamic>> loginPatient(String patientId) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/patient/login'),
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: {'patient_id': patientId},
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {'success': false, 'message': 'Login failed'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  static Future<Map<String, dynamic>> saveProfile({
    required String patientId,
    required Map<String, String> profileData,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/patient/profile/save/$patientId'),
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: profileData,
      );
      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {'success': false, 'message': 'Profile save failed'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  static Future<Map<String, dynamic>> submitCheckin({
    required String patientId,
    required Map<String, dynamic> checkinData,
  }) async {
    try {
      final formData =
          checkinData.map((key, value) => MapEntry(key, value.toString()));

      final response = await http.post(
        Uri.parse('$baseUrl/patient/checkin/$patientId'),
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: formData,
      );

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {'success': false, 'message': 'Check-in failed'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  static Future<DashboardData?> getDashboard(String patientId) async {
    try {
      final response =
          await http.get(Uri.parse('$baseUrl/patient/dashboard/$patientId'));

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        if (data['success'] == true) {
          return DashboardData.fromJson(data);
        }
      }
      return null;
    } catch (e) {
      print('Dashboard error: $e');
      return null;
    }
  }

  static Future<Map<String, dynamic>> uploadPrescription({
    required String patientId,
    required File imageFile,
  }) async {
    try {
      var request = http.MultipartRequest(
        'POST',
        Uri.parse('$baseUrl/prescription/upload/$patientId'),
      );

      request.files.add(await http.MultipartFile.fromPath('file', imageFile.path));
      var streamedResponse = await request.send();
      var response = await http.Response.fromStream(streamedResponse);

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {'success': false, 'message': 'Upload failed'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Upload error: $e'};
    }
  }

  // ============================================================
  // 💚 GENERAL (NON-CANCER) USER ENDPOINTS
  // ============================================================

  static Future<Map<String, dynamic>> registerGeneralUser({
    required String name,
    required int age,
    required String gender,
    required String contact,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/general/register'),
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: {
          'name': name,
          'age': age.toString(),
          'gender': gender,
          'contact': contact,
        },
      );

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {'success': false, 'message': 'Registration failed'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }

  static Future<Map<String, dynamic>> submitGeneralCheckin({
    required int patientId,
    required double sleepHours,
    required int stepsCount,
    required int activeMinutes,
    required double calories,
    required double waterIntake,
  }) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/general/checkin/$patientId'),
        headers: {'Content-Type': 'application/x-www-form-urlencoded'},
        body: {
          'sleep_hours': sleepHours.toString(),
          'steps_count': stepsCount.toString(),
          'active_minutes': activeMinutes.toString(),
          'calories': calories.toString(),
          'water_intake': waterIntake.toString(),
        },
      );

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        return {'success': false, 'message': 'Check-in failed'};
      }
    } catch (e) {
      return {'success': false, 'message': 'Connection error: $e'};
    }
  }
}
