// lib/models/patient_model.dart

class Patient {
  final String patientId;
  final String name;
  final String gender;
  final int age;
  final String cancerType;
  final String cancerStage;
  final String speciality;
  final bool profileCompleted;

  Patient({
    required this.patientId,
    required this.name,
    required this.gender,
    required this.age,
    required this.cancerType,
    required this.cancerStage,
    required this.speciality,
    this.profileCompleted = false,
  });

  factory Patient.fromJson(Map<String, dynamic> json) {
    return Patient(
      patientId: json['patient_id'] ?? '',
      name: json['name'] ?? 'Unknown',
      gender: json['gender'] ?? 'Unknown',
      age: json['age'] ?? 0,
      cancerType: json['cancer_type'] ?? 'N/A',
      cancerStage: json['cancer_stage'] ?? 'N/A',
      speciality: json['speciality'] ?? 'General',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'patient_id': patientId,
      'name': name,
      'gender': gender,
      'age': age,
      'cancer_type': cancerType,
      'cancer_stage': cancerStage,
      'speciality': speciality,
    };
  }
}

class CheckIn {
  final String? date;
  final int? painLevel;
  final int? fatigueLevel;
  final String? appetite;
  final int? sleepHours;
  final String? exerciseDone;
  final int? headacheLevel;
  final String? visionIssue;
  final String? dizziness;
  final int? riskScore;
  final int? alertFlag;

  CheckIn({
    this.date,
    this.painLevel,
    this.fatigueLevel,
    this.appetite,
    this.sleepHours,
    this.exerciseDone,
    this.headacheLevel,
    this.visionIssue,
    this.dizziness,
    this.riskScore,
    this.alertFlag,
  });

  factory CheckIn.fromJson(Map<String, dynamic> json) {
    return CheckIn(
      date: json['date'],
      painLevel: json['pain_level'],
      fatigueLevel: json['fatigue_level'],
      appetite: json['appetite'],
      sleepHours: json['sleep_hours'],
      exerciseDone: json['exercise_done'],
      headacheLevel: json['headache_level'],
      visionIssue: json['vision_issue'],
      dizziness: json['dizziness'],
      riskScore: json['risk_score'],
      alertFlag: json['alert_flag'],
    );
  }
}

class DashboardData {
  final Patient patient;
  final bool profileCompleted;
  final CheckIn? lastCheckin;
  final List<CheckIn> recentCheckins;
  final AIRisk aiRisk;

  DashboardData({
    required this.patient,
    required this.profileCompleted,
    this.lastCheckin,
    required this.recentCheckins,
    required this.aiRisk,
  });

  factory DashboardData.fromJson(Map<String, dynamic> json) {
    var patientJson = json['patient'] ?? {};
    var lastCheckinJson = json['last_checkin'];
    var recentCheckinsJson = json['recent_checkins'] as List? ?? [];
    var aiRiskJson = json['ai_risk'] ?? {};

    return DashboardData(
      patient: Patient.fromJson(patientJson),
      profileCompleted: json['profile_completed'] ?? false,
      lastCheckin:
          lastCheckinJson != null ? CheckIn.fromJson(lastCheckinJson) : null,
      recentCheckins:
          recentCheckinsJson.map((c) => CheckIn.fromJson(c)).toList(),
      aiRisk: AIRisk.fromJson(aiRiskJson),
    );
  }
}

// ✅ UPDATED AI RISK MODEL (with message field)
class AIRisk {
  final String riskLevel;
  final String reason;
  final String? message; // 🧠 optional AI Assistant message

  AIRisk({
    required this.riskLevel,
    required this.reason,
    this.message,
  });

  factory AIRisk.fromJson(Map<String, dynamic> json) {
    return AIRisk(
      riskLevel: json['risk_level'] ?? 'Low',
      reason: json['reason'] ?? 'Stable',
      message: json['message'], // ✅ reads from backend
    );
  }
}
