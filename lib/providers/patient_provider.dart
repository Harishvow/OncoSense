import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/patient_model.dart';
import '../services/api_service.dart';

class PatientProvider with ChangeNotifier {
  Patient? _currentPatient;
  DashboardData? _dashboardData;
  bool _isLoading = false;

  Patient? get currentPatient => _currentPatient;
  DashboardData? get dashboardData => _dashboardData;
  bool get isLoading => _isLoading;

  // ============================================================
  // 🔹 SET & GET PATIENT DATA
  // ============================================================
  void setPatient(Patient patient) {
    _currentPatient = patient;
    notifyListeners();
  }

  // ============================================================
  // 🔹 LOGIN + SAVE SESSION LOCALLY
  // ============================================================
  Future<bool> login(String patientId) async {
    _isLoading = true;
    notifyListeners();

    final result = await ApiService.loginPatient(patientId);
    _isLoading = false;

    if (result['success'] == true) {
      _currentPatient = Patient.fromJson(result);
      await _saveSession(_currentPatient!);
      notifyListeners();
      return true;
    }

    notifyListeners();
    return false;
  }

  // ============================================================
  // 🔹 LOAD DASHBOARD DATA
  // ============================================================
  Future<void> loadDashboard() async {
    if (_currentPatient == null) return;

    _isLoading = true;
    notifyListeners();

    _dashboardData = await ApiService.getDashboard(_currentPatient!.patientId);

    _isLoading = false;
    notifyListeners();
  }

  // ============================================================
  // 🔹 LOGOUT + CLEAR LOCAL SESSION
  // ============================================================
  Future<void> logout() async {
    _currentPatient = null;
    _dashboardData = null;
    notifyListeners();

    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('patient_id');
    await prefs.remove('patient_name');
  }

  // ============================================================
  // 🔹 AUTO LOGIN (RESTORE SESSION)
  // ============================================================
  Future<bool> tryAutoLogin() async {
    final prefs = await SharedPreferences.getInstance();
    final savedId = prefs.getString('patient_id');
    final savedName = prefs.getString('patient_name');

    if (savedId != null && savedName != null) {
      _currentPatient = Patient(
        patientId: savedId,
        name: savedName,
        gender: '',
        age: 0,
        cancerType: '',
        cancerStage: '',
        speciality: '',
      );

      // Optionally reload dashboard
      await loadDashboard();

      notifyListeners();
      return true;
    }
    return false;
  }

  // ============================================================
  // 🔹 INTERNAL SAVE SESSION
  // ============================================================
  Future<void> _saveSession(Patient patient) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('patient_id', patient.patientId);
    await prefs.setString('patient_name', patient.name);
  }
}
