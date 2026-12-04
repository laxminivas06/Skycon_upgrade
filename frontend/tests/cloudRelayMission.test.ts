import test, { after } from 'node:test';
import assert from 'node:assert/strict';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';

import { mavlinkService, CloudApiError } from '../src/services/mavlinkService';
import {
  groundStationMissionService,
  uploadGroundStationMission,
  executeVerifiedMission,
} from '../src/services/groundStationMissionService';
import { customRouteService } from '../src/services/customRouteService';
import ManualMissionControlCard, {
  canAuthorizeAndExecute,
} from '../src/features/dashboard/ManualMissionControlCard';
import { DashboardTelemetryData } from '../src/hooks/useDashboardTelemetry';

after(() => {
  mavlinkService.resetCloudStateForTests();
  customRouteService.clearRoute();
});

interface MockFetchCall {
  url: string;
  method: string;
  body: any;
}

function makeJsonResponse(body: any, status: number = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'Content-Type': 'application/json' },
  });
}

function makeDashboardTelemetry(linkAlive: boolean = true): DashboardTelemetryData {
  const conn = mavlinkService.getConnectionState();
  const raw = mavlinkService.getTelemetry();
  return {
    isFixture: false,
    isConnected: linkAlive,
    isConnecting: false,
    isArmed: raw.isArmed,
    flightMode: raw.flightMode || 'STABILIZE',
    satellites: raw.gps.satellites || 12,
    hdop: raw.gps.hdop || 0.9,
    batteryPercent: raw.batteryPercent || 85,
    batteryVoltage: raw.batteryVoltage || 15.2,
    altitudeMeters: raw.altitude || 0,
    speedMs: raw.groundSpeed || 0,
    verticalSpeedMs: raw.verticalSpeed || 0,
    headingDeg: raw.heading || 0,
    rollDeg: raw.roll || 0,
    pitchDeg: raw.pitch || 0,
    latitude: raw.latitude || 17.385,
    longitude: raw.longitude || 78.4867,
    gpsAltitudeMeters: raw.altitudeMsl || 540,
    gpsFixType: raw.gps.fixType || '3D_FIX',
    isGpsLocked: raw.gps.isLocked,
    isGpsValid: raw.gps.isLocked,
    lastGpsUpdate: Date.now(),
    gpsAgeMs: 100,
    gpsStatusMessage: '3D FIX (12 Sats)',
    flightTimeStr: '00:00',
    rcSignalDetected: true,
    rcOverrideEnabled: false,
    rcRssi: 90,
    rcStatus: 'RC CONNECTED / ON',
    magFieldStrength: 480,
    isCompassHealthy: true,
    isCompassCalibrated: true,
    ekfHealthy: true,
    isStale: !linkAlive,
    isLinkLost: !linkAlive,
    isTelemetryAvailable: linkAlive,
    rawTelemetry: raw,
    rawConnectionState: conn,
  };
}

function installGlobalFetchMock(
  handler: (url: string, method: string, body: any, call: MockFetchCall) => Promise<Response> | Response
) {
  const originalFetch = globalThis.fetch;
  const originalWebSocket = (globalThis as any).WebSocket;
  const calls: MockFetchCall[] = [];
  let wsAttempted = 0;

  (globalThis as any).WebSocket = class ForbiddenWebSocket {
    constructor() {
      wsAttempted++;
      throw new Error('WebSocket forbidden in Cloud-Only GCS frontend');
    }
  };

  globalThis.fetch = (async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === 'string' ? input : input.toString();
    const method = (init?.method || 'GET').toUpperCase();
    let body: any = null;
    if (typeof init?.body === 'string') {
      try {
        body = JSON.parse(init.body);
      } catch {
        body = init.body;
      }
    }
    const call: MockFetchCall = { url, method, body };
    calls.push(call);
    return await handler(url, method, body, call);
  }) as typeof fetch;

  return {
    calls,
    getWsAttemptCount: () => wsAttempted,
    restore: () => {
      globalThis.fetch = originalFetch;
      (globalThis as any).WebSocket = originalWebSocket;
    },
  };
}

async function seedLiveTelemetry(overrides: Record<string, any> = {}) {
  const payload = {
    ok: true,
    link_alive: true,
    telemetry_age_sec: 0.3,
    latest_upload: null,
    telemetry: {
      connected: true,
      flight_mode: 'STABILIZE',
      armed: false,
      lat: 17.385,
      lon: 78.4867,
      relative_alt: 0.0,
      alt_amsl: 540.0,
      climb_rate: 0.0,
      ground_speed: 0.0,
      gps_fix_type: 3,
      satellites: 14,
      hdop: 0.8,
      voltage_battery: 15.6,
      current_battery: 0.5,
      battery_remaining: 92,
      current_wp_seq: 0,
      last_reached_wp_seq: 0,
      statustext_log: [],
      ...overrides,
    },
  };
  const mock = installGlobalFetchMock(() => makeJsonResponse(payload, 200));
  try {
    await mavlinkService.pollTelemetryOnce();
  } finally {
    mock.restore();
  }
}

test('1. Circle, Rectangle & Custom Waypoints upload via POST /api/mission/upload & poll status without WS/USB', async () => {
  mavlinkService.resetCloudStateForTests();
  groundStationMissionService.clearMission();
  customRouteService.clearRoute();
  await seedLiveTelemetry();

  const home = { latitude: 17.385, longitude: 78.4867, altitude: 0, timestamp: Date.now(), isSet: true };
  let uploadSeq = 0;
  let statusPollsForCurrent = 0;

  const mock = installGlobalFetchMock((url, method) => {
    if (url.endsWith('/api/mission/upload') && method === 'POST') {
      uploadSeq++;
      statusPollsForCurrent = 0;
      const expected = uploadSeq === 1 ? 15 : uploadSeq === 2 ? 8 : 6;
      return makeJsonResponse({
        ok: true,
        upload_id: `UPL_TEST_${uploadSeq}`,
        cmd_id: `CMD_UPL_${uploadSeq}`,
        expected_count: expected,
        status: 'QUEUED',
      });
    }
    if (url.includes('/api/mission/upload-status/')) {
      statusPollsForCurrent++;
      const expected = uploadSeq === 1 ? 15 : uploadSeq === 2 ? 8 : 6;
      if (statusPollsForCurrent === 1) {
        return makeJsonResponse({
          upload_id: `UPL_TEST_${uploadSeq}`,
          status: 'UPLOADING',
          expected_count: expected,
          verified_count: 0,
          verified: false,
          error_message: null,
          updated_at: Date.now() / 1000,
        });
      }
      return makeJsonResponse({
        upload_id: `UPL_TEST_${uploadSeq}`,
        status: 'VERIFIED',
        expected_count: expected,
        verified_count: expected,
        verified: true,
        error_message: null,
        updated_at: Date.now() / 1000,
      });
    }
    if (url.includes('/api/mission/clear')) {
      return makeJsonResponse({ ok: true, cmd_id: 'CMD_CLR', status: 'PENDING' });
    }
    throw new Error(`Unexpected fetch: ${method} ${url}`);
  });

  try {
    // A. Circle Mission
    const circleMission = groundStationMissionService.generateCircleMission(
      { lat: 17.3852, lng: 78.4869 },
      15,
      home,
      7,
      2.5,
      'CCW',
      true,
      1
    );
    const cRes = await uploadGroundStationMission(circleMission);
    assert.equal(cRes.ok, true);
    assert.equal(cRes.uploadId, 'UPL_TEST_1');
    assert.equal(cRes.verifiedCount, 15);
    assert.equal(cRes.expectedCount, 15);
    const circleUploadBody = mock.calls.find((c) => c.url.endsWith('/api/mission/upload'))?.body;
    assert.equal(circleUploadBody.mission_type, 'circle');
    assert.equal(circleUploadBody.direction, 'CCW');
    assert.equal(circleUploadBody.radius_m, 15);
    assert.equal(circleUploadBody.altitude_m, 7);

    // B. Rectangle Mission
    const rectMission = groundStationMissionService.generateRectangleMission(
      [
        { lat: 17.3851, lng: 78.4867 },
        { lat: 17.3854, lng: 78.4870 },
      ],
      home,
      8,
      3.0
    );
    const rRes = await uploadGroundStationMission(rectMission);
    assert.equal(rRes.ok, true);
    assert.equal(rRes.uploadId, 'UPL_TEST_2');
    assert.equal(rRes.verifiedCount, 8);
    const rectCall = mock.calls.filter((c) => c.url.endsWith('/api/mission/upload'))[1];
    assert.equal(rectCall.body.mission_type, 'rectangle');
    assert.equal(rectCall.body.points.length, 5); // 4 corners + closing corner

    // C. Custom Waypoints Mission
    const wpMission = groundStationMissionService.generateWaypointMission(
      [
        { lat: 17.3851, lng: 78.4867 },
        { lat: 17.3853, lng: 78.4868 },
        { lat: 17.3854, lng: 78.4871 },
      ],
      home,
      9,
      3.5
    );
    const wRes = await uploadGroundStationMission(wpMission);
    assert.equal(wRes.ok, true);
    assert.equal(wRes.uploadId, 'UPL_TEST_3');
    assert.equal(wRes.verifiedCount, 6);
    const wpCall = mock.calls.filter((c) => c.url.endsWith('/api/mission/upload'))[2];
    assert.equal(wpCall.body.mission_type, 'waypoints');
    assert.equal(wpCall.body.points.length, 3);

    // Verify canAuthorizeAndExecute is unlocked and HTML shows EEPROM VERIFIED badge
    const vState = groundStationMissionService.getVerificationState();
    assert.equal(
      canAuthorizeAndExecute({
        linkAlive: mavlinkService.getCloudState().linkAlive,
        uploadState: vState.uploadState,
        verifiedUploadId: vState.verifiedUploadId,
        verifiedCount: vState.verifiedCount,
        expectedCount: vState.expectedCount,
        uiPhase: vState.uiPhase,
      }),
      true
    );

    const html = renderToStaticMarkup(
      React.createElement(ManualMissionControlCard, {
        telemetry: makeDashboardTelemetry(true),
        onOpenPreflightModal: () => {},
        onUploadWaypoints: async () => true,
        onEmergencyRTL: () => {},
      })
    );
    assert.ok(html.includes('EEPROM VERIFIED (6/6 WPs)'), 'Expected verified badge in rendered UI');
    assert.equal(mock.getWsAttemptCount(), 0);
  } finally {
    mock.restore();
  }
});

test('2. Mismatched verified_count !== expected_count rejects verification and keeps Execute blocked', async () => {
  mavlinkService.resetCloudStateForTests();
  groundStationMissionService.clearMission();
  await seedLiveTelemetry();

  const home = { latitude: 17.385, longitude: 78.4867, altitude: 0, timestamp: Date.now(), isSet: true };
  groundStationMissionService.generateCircleMission(
    { lat: 17.3852, lng: 78.4869 },
    15,
    home,
    7,
    2.0,
    'CW',
    true,
    1
  );

  const mock = installGlobalFetchMock((url, method) => {
    if (url.endsWith('/api/mission/upload') && method === 'POST') {
      return makeJsonResponse({
        ok: true,
        upload_id: 'UPL_MISMATCH',
        cmd_id: 'CMD_MISMATCH',
        expected_count: 15,
        status: 'QUEUED',
      });
    }
    if (url.endsWith('/api/mission/upload-status/UPL_MISMATCH')) {
      // Deliberate mismatch: server says VERIFIED but only 12/15 items verified!
      return makeJsonResponse({
        upload_id: 'UPL_MISMATCH',
        status: 'VERIFIED',
        expected_count: 15,
        verified_count: 12,
        verified: true,
        error_message: null,
        updated_at: Date.now() / 1000,
      });
    }
    if (url.endsWith('/api/mission/execute')) {
      throw new Error('Execute must NOT be called after EEPROM count mismatch');
    }
    return makeJsonResponse({ ok: true });
  });

  try {
    const res = await uploadGroundStationMission(groundStationMissionService.getCurrentMission());
    assert.equal(res.ok, false);
    assert.match(res.error || '', /mismatch|12\/15|expected 15/i);

    const vState = groundStationMissionService.getVerificationState();
    assert.equal(vState.uploadState, 'FAILED');
    assert.equal(vState.verifiedUploadId, null);
    assert.equal(
      canAuthorizeAndExecute({
        linkAlive: true,
        uploadState: vState.uploadState,
        verifiedUploadId: vState.verifiedUploadId,
        verifiedCount: vState.verifiedCount,
        expectedCount: vState.expectedCount,
        uiPhase: vState.uiPhase,
      }),
      false
    );

    const execBlock = await groundStationMissionService.startGroundStationMission();
    assert.equal(execBlock.success, false);
    assert.equal(
      mock.calls.filter((c) => c.url.endsWith('/api/mission/execute')).length,
      0
    );

    const html = renderToStaticMarkup(
      React.createElement(ManualMissionControlCard, {
        telemetry: makeDashboardTelemetry(true),
        onOpenPreflightModal: () => {},
        onUploadWaypoints: async () => false,
        onEmergencyRTL: () => {},
      })
    );
    assert.ok(!html.includes('EEPROM VERIFIED ('), 'Must NOT display green verified badge on mismatch');
    assert.ok(html.includes('AUTHORIZE &amp; EXECUTE MISSION'));
    assert.match(html, /disabled=""[^>]*>.*?AUTHORIZE &amp; EXECUTE MISSION/i);
  } finally {
    mock.restore();
  }
});

test('3. Editing any shape parameter or map coordinate immediately clears verifiedUploadId and disables Execute', async () => {
  mavlinkService.resetCloudStateForTests();
  groundStationMissionService.clearMission();
  await seedLiveTelemetry();

  const home = { latitude: 17.385, longitude: 78.4867, altitude: 0, timestamp: Date.now(), isSet: true };

  const mock = installGlobalFetchMock((url, method) => {
    if (url.endsWith('/api/mission/upload') && method === 'POST') {
      return makeJsonResponse({
        ok: true,
        upload_id: 'UPL_EDIT_TEST',
        cmd_id: 'CMD_EDIT_TEST',
        expected_count: 15,
        status: 'QUEUED',
      });
    }
    if (url.endsWith('/api/mission/upload-status/UPL_EDIT_TEST')) {
      return makeJsonResponse({
        upload_id: 'UPL_EDIT_TEST',
        status: 'VERIFIED',
        expected_count: 15,
        verified_count: 15,
        verified: true,
        error_message: null,
        updated_at: Date.now() / 1000,
      });
    }
    if (url.endsWith('/api/mission/clear')) {
      return makeJsonResponse({ ok: true, cmd_id: 'CMD_CLR', status: 'PENDING' });
    }
    throw new Error(`Unexpected call: ${method} ${url}`);
  });

  async function verifyCircle() {
    groundStationMissionService.generateCircleMission(
      { lat: 17.3852, lng: 78.4869 },
      15,
      home,
      7,
      2.0,
      'CW',
      true,
      1
    );
    const up = await uploadGroundStationMission(groundStationMissionService.getCurrentMission());
    assert.equal(up.ok, true);
    assert.equal(groundStationMissionService.getVerificationState().verifiedUploadId, 'UPL_EDIT_TEST');
  }

  function assertInvalidated(label: string) {
    const v = groundStationMissionService.getVerificationState();
    assert.equal(v.verifiedUploadId, null, `${label}: verifiedUploadId must be null`);
    assert.equal(v.verifiedCount, 0, `${label}: verifiedCount must be 0`);
    assert.equal(v.uploadState, 'IDLE', `${label}: uploadState must be IDLE`);
    assert.equal(
      canAuthorizeAndExecute({
        linkAlive: true,
        uploadState: v.uploadState,
        verifiedUploadId: v.verifiedUploadId,
        verifiedCount: v.verifiedCount,
        expectedCount: v.expectedCount,
        uiPhase: v.uiPhase,
      }),
      false,
      `${label}: Execute must be disabled`
    );
    // Re-hydrating stale telemetry with old UPL_EDIT_TEST must NOT override dirty edit state
    groundStationMissionService.hydrateFromTelemetry(
      {
        upload_id: 'UPL_EDIT_TEST',
        status: 'VERIFIED',
        expected_count: 15,
        verified_count: 15,
        verified: true,
        error_message: null,
      },
      'STABILIZE',
      false
    );
    assert.equal(
      groundStationMissionService.getVerificationState().verifiedUploadId,
      null,
      `${label}: Stale telemetry must not re-hydrate invalidated upload`
    );
  }

  try {
    await verifyCircle();
    groundStationMissionService.setCircleRadius(22);
    assertInvalidated('radius edit');

    await verifyCircle();
    groundStationMissionService.setDefaultAltitude(12, true);
    assertInvalidated('altitude edit');

    await verifyCircle();
    groundStationMissionService.setDefaultSpeed(4.0);
    assertInvalidated('speed edit');

    await verifyCircle();
    groundStationMissionService.setCircleLaps(3);
    assertInvalidated('laps edit');

    await verifyCircle();
    groundStationMissionService.setCircleDirection('CCW');
    assertInvalidated('direction edit');

    await verifyCircle();
    groundStationMissionService.updateWaypointPosition(0, 17.386, 78.4875);
    assertInvalidated('map waypoint drag');

    await verifyCircle();
    groundStationMissionService.setDrawingTool('rectangle');
    assertInvalidated('shape tool switch');

    await verifyCircle();
    await groundStationMissionService.deleteMission();
    assertInvalidated('clear mission');

    // Fresh boot hydration check (Ctrl+Shift+R equivalent without dirty edit)
    groundStationMissionService.invalidateVerification(null, true);
    // Force clean boot state simulation via fresh telemetry with new upload_id
    (groundStationMissionService as any).verificationState.dirty = false;
    groundStationMissionService.hydrateFromTelemetry(
      {
        upload_id: 'UPL_FRESH_REBOOT',
        status: 'VERIFIED',
        expected_count: 15,
        verified_count: 15,
        verified: true,
        error_message: null,
      },
      'STABILIZE',
      false
    );
    assert.equal(
      groundStationMissionService.getVerificationState().verifiedUploadId,
      'UPL_FRESH_REBOOT'
    );
  } finally {
    mock.restore();
  }
});

test('4. Execute fires single POST /api/mission/execute and surfaces exact STATUSTEXT failure without GUIDED fallback', async () => {
  mavlinkService.resetCloudStateForTests();
  groundStationMissionService.clearMission();

  let cmdPollCount = 0;
  const mock = installGlobalFetchMock((url, method) => {
    if (url.endsWith('/api/telemetry') && method === 'GET') {
      return makeJsonResponse({
        ok: true,
        link_alive: true,
        telemetry_age_sec: 0.2,
        telemetry: {
          connected: true,
          flight_mode: 'GUIDED',
          armed: false,
          lat: 17.385,
          lon: 78.4867,
          gps_fix_type: 3,
          satellites: 12,
          hdop: 0.9,
          voltage_battery: 15.1,
          battery_remaining: 88,
          statustext_log: [
            { ts: 1000, severity: 2, text: 'Arm: Pitch/Roll is not neutral' },
            { ts: 1000, severity: 2, text: 'Arm: Pitch/Roll is not neutral' }, // duplicate
            { ts: 1001, severity: 6, text: 'EKF3 is using GPS' },
          ],
        },
      });
    }
    if (url.endsWith('/api/mission/execute') && method === 'POST') {
      return makeJsonResponse({
        ok: true,
        cmd_id: 'CMD_EXEC_FAIL',
        upload_id: 'UPL_VERIFIED_99',
        status: 'PENDING',
      });
    }
    if (url.endsWith('/api/command/status/CMD_EXEC_FAIL')) {
      cmdPollCount++;
      if (cmdPollCount === 1) {
        return makeJsonResponse({
          ok: true,
          cmd_id: 'CMD_EXEC_FAIL',
          cmd_type: 'EXECUTE_MISSION',
          priority: 10,
          status: 'CLAIMED',
          result: null,
          error_message: null,
        });
      }
      return makeJsonResponse({
        ok: true,
        cmd_id: 'CMD_EXEC_FAIL',
        cmd_type: 'EXECUTE_MISSION',
        priority: 10,
        status: 'FAILED',
        result: { aborted_stage: 'ARM' },
        error_message: 'Arming rejected: Arm: Pitch/Roll is not neutral',
      });
    }
    throw new Error(`Forbidden fallback or unexpected endpoint: ${method} ${url}`);
  });

  try {
    await mavlinkService.pollTelemetryOnce();
    // Deduplication check for STATUSTEXT
    assert.equal(mavlinkService.getCloudState().statustextLog.length, 2);

    const execResult = await executeVerifiedMission('UPL_VERIFIED_99');
    assert.equal(execResult.ok, false);
    assert.equal(execResult.error, 'Arming rejected: Arm: Pitch/Roll is not neutral');

    const execCalls = mock.calls.filter((c) => c.url.endsWith('/api/mission/execute'));
    assert.equal(execCalls.length, 1, 'Execute must fire exactly one POST /api/mission/execute');
    assert.equal(execCalls[0].body.upload_id, 'UPL_VERIFIED_99');

    // Ensure ZERO sequential GUIDED / set-mode / arm / takeoff / reposition calls
    const forbiddenFallbackCalls = mock.calls.filter(
      (c) =>
        c.url.includes('/api/command/set-mode') ||
        c.url.includes('/api/command/arm') ||
        c.url.includes('/api/command/takeoff') ||
        c.url.includes('/api/command/reposition')
    );
    assert.equal(forbiddenFallbackCalls.length, 0);
    assert.equal(groundStationMissionService.getVerificationState().uiPhase, 'ERROR');

    // Check strict HTTP error propagation (e.g. 503 offline telemetry)
    const errMock = installGlobalFetchMock(() =>
      makeJsonResponse(
        { ok: false, error: 'Telemetry link stale (8.2s old > 5.0s); refusing mission execution.' },
        503
      )
    );
    try {
      await assert.rejects(
        () => mavlinkService.executeMission('UPL_VERIFIED_99'),
        (err: any) => err instanceof CloudApiError && err.status === 503 && /5\.0s/.test(err.message)
      );
    } finally {
      errMock.restore();
    }
  } finally {
    mock.restore();
  }
});

test('5. Clicking RTL calls POST /api/command/rtl immediately even while upload/execute is active', async () => {
  mavlinkService.resetCloudStateForTests();
  groundStationMissionService.clearMission();
  await seedLiveTelemetry();

  const home = { latitude: 17.385, longitude: 78.4867, altitude: 0, timestamp: Date.now(), isSet: true };
  groundStationMissionService.generateCircleMission(
    { lat: 17.3852, lng: 78.4869 },
    15,
    home,
    7,
    2.0,
    'CW',
    true,
    1
  );

  let uploadPolls = 0;
  let rtlDispatchedDuringUpload = false;

  const mock = installGlobalFetchMock((url, method) => {
    if (url.endsWith('/api/mission/upload') && method === 'POST') {
      return makeJsonResponse({
        ok: true,
        upload_id: 'UPL_ACTIVE_RTL',
        cmd_id: 'CMD_UPL_RTL',
        expected_count: 15,
        status: 'QUEUED',
      });
    }
    if (url.endsWith('/api/mission/upload-status/UPL_ACTIVE_RTL')) {
      uploadPolls++;
      // Stay in UPLOADING for first few polls while RTL is fired concurrently
      if (uploadPolls < 3) {
        return makeJsonResponse({
          upload_id: 'UPL_ACTIVE_RTL',
          status: 'UPLOADING',
          expected_count: 15,
          verified_count: 4,
          verified: false,
          error_message: null,
          updated_at: Date.now() / 1000,
        });
      }
      return makeJsonResponse({
        upload_id: 'UPL_ACTIVE_RTL',
        status: 'VERIFIED',
        expected_count: 15,
        verified_count: 15,
        verified: true,
        error_message: null,
        updated_at: Date.now() / 1000,
      });
    }
    if (url.endsWith('/api/command/rtl') && method === 'POST') {
      if (groundStationMissionService.getVerificationState().uiPhase === 'UPLOADING') {
        rtlDispatchedDuringUpload = true;
      }
      return makeJsonResponse({
        ok: true,
        cmd_id: 'CMD_RTL_NOW',
        mode: 'RTL',
        priority: 1,
        status: 'PENDING',
      });
    }
    throw new Error(`Unexpected request: ${method} ${url}`);
  });

  try {
    const uploadPromise = uploadGroundStationMission(groundStationMissionService.getCurrentMission());
    // Wait briefly so upload polling is actively mid-flight
    await new Promise((r) => setTimeout(r, 120));
    assert.equal(groundStationMissionService.getVerificationState().uiPhase, 'UPLOADING');

    const rtlResp = await mavlinkService.sendRtl('Emergency during active upload');
    assert.equal(rtlResp.cmd_id, 'CMD_RTL_NOW');
    assert.equal(rtlResp.priority, 1);
    assert.equal(rtlDispatchedDuringUpload, true);

    await uploadPromise;
    assert.equal(mock.calls.filter((c) => c.url.endsWith('/api/command/rtl')).length, 1);
  } finally {
    mock.restore();
  }
});
