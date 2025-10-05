// lib/models/symptom_model.dart

class SymptomEntry {
  final String id;
  final String patientId;
  final Map<String, double> symptoms;
  final double riskScore;
  final String riskLevel;
  final DateTime recordedAt;
  final bool synced;

  SymptomEntry({
    required this.id,
    required this.patientId,
    required this.symptoms,
    required this.riskScore,
    required this.riskLevel,
    required this.recordedAt,
    this.synced = false,
  });

  factory SymptomEntry.fromJson(Map<String, dynamic> json) {
    return SymptomEntry(
      id: json['id'] ?? '',
      patientId: json['patient_id'] ?? '',
      symptoms: Map<String, double>.from(json['symptoms'] ?? {}),
      riskScore: (json['risk_score'] ?? 0.0).toDouble(),
      riskLevel: json['risk_level'] ?? 'unknown',
      recordedAt: DateTime.parse(json['recorded_at'] ?? DateTime.now().toIso8601String()),
      synced: json['synced'] ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'patient_id': patientId,
      'symptoms': symptoms,
      'risk_score': riskScore,
      'risk_level': riskLevel,
      'recorded_at': recordedAt.toIso8601String(),
      'synced': synced,
    };
  }
}

class RiskResult {
  final double riskScore;
  final String riskLevel;
  final String urgency;
  final bool alertDoctor;
  final List<ConcerningFactor> concerningFactors;
  final List<Recommendation> recommendations;

  RiskResult({
    required this.riskScore,
    required this.riskLevel,
    required this.urgency,
    required this.alertDoctor,
    required this.concerningFactors,
    required this.recommendations,
  });

  factory RiskResult.fromJson(Map<String, dynamic> json) {
    return RiskResult(
      riskScore: (json['risk_score'] ?? 0.0).toDouble(),
      riskLevel: json['risk_level'] ?? 'unknown',
      urgency: json['urgency'] ?? 'routine',
      alertDoctor: json['alert_doctor'] ?? false,
      concerningFactors: (json['concerning_factors'] as List?)
              ?.map((f) => ConcerningFactor.fromJson(f))
              .toList() ??
          [],
      recommendations: (json['recommendations'] as List?)
              ?.map((r) => Recommendation.fromJson(r))
              .toList() ??
          [],
    );
  }
}

class ConcerningFactor {
  final String symptom;
  final double severity;
  final String concernLevel;

  ConcerningFactor({
    required this.symptom,
    required this.severity,
    required this.concernLevel,
  });

  factory ConcerningFactor.fromJson(Map<String, dynamic> json) {
    return ConcerningFactor(
      symptom: json['symptom'] ?? '',
      severity: (json['severity'] ?? 0.0).toDouble(),
      concernLevel: json['concern_level'] ?? 'normal',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'symptom': symptom,
      'severity': severity,
      'concern_level': concernLevel,
    };
  }
}

class Recommendation {
  final String title;
  final String description;
  final String urgency;

  Recommendation({
    required this.title,
    required this.description,
    required this.urgency,
  });

  factory Recommendation.fromJson(Map<String, dynamic> json) {
    return Recommendation(
      title: json['title'] ?? '',
      description: json['description'] ?? '',
      urgency: json['urgency'] ?? 'normal',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'title': title,
      'description': description,
      'urgency': urgency,
    };
  }
}
