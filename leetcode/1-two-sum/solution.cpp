class Solution {
public:
    vector<int> twoSum(vector<int>& nums, int target) {
        unordered_map<int, int> numToIdx;
        for (int i = 0; i < nums.size(); ++i) {
            int complement = target - nums[i];
            auto it = numToIdx.find(complement);
            if (it != numToIdx.end()) {
                return {it->second, i};
            }
            numToIdx[nums[i]] = i;
        }
        return {};
    }
};